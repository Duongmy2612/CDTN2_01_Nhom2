"""Đối chiếu số liệu độc lập (buổi 10): mọi con số chính trên dashboard được tính lại TRỰC TIẾP từ tệp dữ liệu đã xử lý
bằng pandas – không gọi lại mã của backend – rồi so với kết quả API đang chạy.

    python scripts/data_audit.py --base http://localhost:8000 --work backend      # thư mục chứa data/processed hoặc processed/
    python scripts/data_audit.py --base http://localhost:8000 --work <FRI_WORK_DIR>

11 nhóm kiểm tra: (A) dữ liệu sạch đúng quy tắc R1–R9; (B) KPI; (C) phân bố sao; (D) chuỗi tháng; (E) chỉ số hài lòng;
(F) chuỗi dự báo và mô hình ngây thơ; (G) mức rủi ro từng sản phẩm tính lại theo quy tắc; (H) chủ đề phàn nàn;
(I) chỉ số mô hình tính lại từ predictions.csv; (J) bằng chứng của trợ lý AI; (K) kiểm tra một sản phẩm cụ thể.
Biên bản: docs/test_report/data_audit_<sample|full>_<ngày>.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parents[1]
ROWS: list[list] = []


def get(base, path, **q):
    url = base + path + ("?" + urllib.parse.urlencode(q) if q else "")
    with urllib.request.urlopen(url, timeout=120) as r:
        return json.loads(r.read())


def post(base, path, body):
    req = urllib.request.Request(base + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def check(group, name, expected, actual, ok=None, tol=None, note=None):
    if ok is None:
        if tol is not None:
            ok = abs(float(expected) - float(actual)) <= tol
        else:
            ok = expected == actual
    ROWS.append([group, name, fmt(expected), fmt(actual), note or ("Đạt" if ok else "SAI")])
    return ok


def fmt(v) -> str:
    if isinstance(v, (bool, np.bool_)):
        return "Đúng" if v else "Sai"
    return str(v)


def months(lst) -> str:
    lst = list(lst)
    return f"{len(lst)} tháng, {lst[0]} → {lst[-1]}" if lst else "0 tháng"


def processed_dir(work: Path) -> Path:
    for p in (work / "processed", work / "data" / "processed"):
        if (p / "reviews_clean.csv").is_file():
            return p
    raise SystemExit(f"Không thấy reviews_clean.csv trong {work}/processed hoặc {work}/data/processed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8000")
    ap.add_argument("--work", default=str(ROOT / "backend"))
    ap.add_argument("--out", default=str(ROOT / "docs" / "test_report"))
    a = ap.parse_args()
    P = processed_dir(Path(a.work)); W = P.parent
    cache = next((c for c in (W / "cache" / "ai_insights.json", W.parent / "cache" / "ai_insights.json") if c.is_file()), None)
    meta = json.load(open(P / "dataset_meta.json", encoding="utf-8"))
    df = pd.read_csv(P / "reviews_clean.csv", dtype={"product_id": str, "user_key": str, "year_month": str}, keep_default_na=False)
    df["text"] = df["text"].astype(str)
    neg = df.score <= 2

    # ---------------- A. dữ liệu sạch đúng R1–R9
    log = meta["clean_log"]
    removed = sum(v for k, v in log.items() if k.startswith("r") and k[1].isdigit())
    check("A", "Số dòng sạch = số dòng gốc − số dòng bị loại (R1–R7)", log["n_raw"] - removed, len(df))
    check("A", "R1: Score là số nguyên 1–5", True, bool(df.score.isin([1, 2, 3, 4, 5]).all()))
    t = pd.to_datetime(df.review_date)
    check("A", "R2: ngày đánh giá trong khoảng 1995 – nay", True, bool((t.dt.year >= 1995).all() and (t <= pd.Timestamp.now()).all()))
    check("A", "R3: không có Text rỗng", 0, int((df.text.str.strip() == "").sum()))
    check("A", "R4: số phiếu hữu ích ≤ tổng phiếu", 0, int((df.helpful_num > df.helpful_den).sum()))
    # R5 so khớp (UserId, Time, Text) trên nội dung GỐC; sau R6 (bỏ thẻ HTML, gộp khoảng trắng) một số ít bản khác nhau
    # ở thẻ HTML/khoảng trắng trở nên trùng – ghi nhận số lượng để biết ảnh hưởng (hạn chế đã biết, không tính là lỗi)
    nd = int(df.duplicated(["user_key", "review_date", "text"]).sum())
    check("A", "R5: bỏ trùng theo nội dung gốc; số bản còn trùng sau khi chuẩn hóa văn bản (R6)", "≤ 0,1 % số dòng",
          f"{nd} ({nd / len(df):.2%})".replace(".", ","), ok=nd / len(df) <= 0.001,
          note="Ghi nhận" if nd and nd / len(df) <= 0.001 else None)
    check("A", "R7: mọi đánh giá ≥ 3 từ", True, bool((df.n_words >= 3).all()))
    check("A", "R8: UserId đã băm (12 ký tự hex)", True, bool(df.user_key.str.fullmatch(r"[0-9a-f]{12}").all()))
    check("A", "R9: đã bỏ cột ProfileName (thông tin cá nhân)", "không còn",
          "còn" if any("profile" in c.lower() for c in df.columns) else "không còn")
    lab = np.where(df.score <= 2, "neg", np.where(df.score == 3, "neu", "pos"))
    check("A", "Nhãn cảm xúc khớp số sao (1–2 Tiêu cực, 3 Trung tính, 4–5 Tích cực)", True, bool((df.sentiment.values == lab).all()))
    check("A", "review_id không trùng", 0, int(df.review_id.duplicated().sum()))

    # ---------------- B. KPI
    k = get(a.base, "/api/kpi")
    avg = df.score.mean()
    check("B", "Số đánh giá", len(df), k["n_reviews"])
    check("B", "Số sản phẩm", df.product_id.nunique(), k["n_products"])
    check("B", "Số người đánh giá", df.user_key.nunique(), k["n_users"])
    check("B", "Điểm sao trung bình", round(avg, 4), k["avg_score"], tol=1e-4)
    check("B", "Tỷ lệ tiêu cực", round(neg.mean(), 4), k["neg_rate"], tol=1e-4)
    check("B", "Chỉ số hài lòng = (điểm TB − 1)/4 × 100", round((avg - 1) / 4 * 100, 2), k["satisfaction_index"], tol=0.01)

    # ---------------- C. phân bố sao
    sd = {x["score"]: x["n"] for x in get(a.base, "/api/eda/score_dist")["data"]}
    vc = df.score.value_counts()
    check("C", "Số đánh giá từng mức 1–5 sao", [int(vc.get(s, 0)) for s in range(1, 6)], [sd[s] for s in range(1, 6)])

    # ---------------- D, E. chuỗi tháng
    g = df.groupby("year_month").agg(n=("score", "size"), avg=("score", "mean"), neg=("sentiment", lambda s: (s == "neg").mean()))
    mo = {x["month"]: x for x in get(a.base, "/api/eda/monthly")["data"]}
    check("D", "Danh sách tháng (từng tháng trùng khớp)", months(g.index), months(mo), ok=list(g.index) == list(mo))
    check("D", "Số đánh giá mỗi tháng", True, all(int(g.n[m]) == mo[m]["n"] for m in g.index))
    check("D", "Điểm TB mỗi tháng (sai lệch lớn nhất)", 0, round(max(abs(g.avg[m] - mo[m]["avg_score"]) for m in g.index), 4), tol=1e-4)
    lf = meta["last_full_month"]
    check("D", f"Chỉ tháng sau tháng trọn vẹn cuối ({lf}) bị đánh dấu chưa trọn", [m for m in g.index if m > lf],
          [m for m, x in mo.items() if x["partial"]])
    sat = {x["month"]: x for x in get(a.base, "/api/satisfaction")["series"]}
    check("E", "Chỉ số hài lòng theo tháng (sai lệch lớn nhất)", 0,
          round(max(abs((g.avg[m] - 1) / 4 * 100 - sat[m]["sat_index"]) for m in sat), 3), tol=0.006)
    check("E", "Chuỗi hài lòng có đủ mọi tháng như biểu đồ tháng (giao diện bỏ tháng chưa trọn khi vẽ cùng dự báo)",
          months(g.index), months(sat), ok=list(g.index) == list(sat))

    # ---------------- F. dự báo
    fc = get(a.base, "/api/forecast", months=12)
    thr = meta.get("monthly_threshold", 700)
    gg = g[g.index <= lf]
    full = pd.period_range(gg.index.min(), lf, freq="M").strftime("%Y-%m")
    nn = gg.n.reindex(full).fillna(0)
    start = max([i for i, m in enumerate(full) if nn[m] < thr], default=-1) + 1
    series = list(full[start:])
    check("F", f"Chuỗi dự báo: các tháng có ≥ {thr} đánh giá, liền mạch đến {lf}", f"{series[0]} → {series[-1]} ({len(series)} tháng)",
          f"{fc['history'][0]['month']} → {fc['history'][-1]['month']} ({len(fc['history'])} tháng)")
    si = ((gg.avg - 1) / 4 * 100)[series]
    test = si.iloc[-12:]; naive = si.iloc[-13]
    mae_naive = round(float((test - naive).abs().mean()), 2)
    bt = fc.get("backtest") or {}
    check("F", "MAE mô hình ngây thơ trên 12 tháng giữ lại (điểm chỉ số)", mae_naive, bt.get("mae_naive"), tol=0.01)
    check("F", "Mô hình dự báo thắng ngây thơ (NFR-04)", True, bool(bt.get("mae_model", 99) < bt.get("mae_naive", 0)))

    # ---------------- G. mức rủi ro từng sản phẩm (tính lại quy tắc, không dùng alert_service)
    end = pd.Period(lf, "M"); ym = pd.PeriodIndex(df.year_month, freq="M")
    w1 = df[(ym > end - 3) & (ym <= end)].groupby("product_id").agg(n1=("score", "size"), a1=("score", "mean"), g1=("sentiment", lambda s: (s == "neg").mean()))
    w0 = df[(ym > end - 6) & (ym <= end - 3)].groupby("product_id").agg(n0=("score", "size"), a0=("score", "mean"))
    r = w1.join(w0, how="inner"); r = r[(r.n1 >= 10) & (r.n0 >= 10)]; d = r.a1 - r.a0
    lvl = np.where((d <= -0.5) | (r.g1 >= 0.40), "high", np.where((d <= -0.25) | (r.g1 >= 0.25), "medium", "low"))
    mine = pd.Series(lvl, index=r.index)
    prod = pd.read_csv(P / "products.csv", dtype={"product_id": str})
    theirs = prod.set_index("product_id").risk_level
    rated = theirs[theirs != "insufficient"]
    check("G", "Tập sản phẩm đủ dữ liệu để xếp mức (≥ 10 đánh giá mỗi cửa sổ 3 tháng)", len(mine), len(rated))
    same = mine.reindex(rated.index)
    check("G", "Mức rủi ro trùng khớp cho từng sản phẩm", len(mine), int((same == rated).sum()))
    api_high = get(a.base, "/api/products", risk="high", page_size=5)["page"]["total"]
    check("G", "Số sản phẩm rủi ro Cao (tính lại / API #10 / KPI)", int((mine == "high").sum()), f"{api_high} / {k['n_high_risk_products']}",
          ok=int((mine == "high").sum()) == api_high == k["n_high_risk_products"])

    # ---------------- H. chủ đề
    tp = get(a.base, "/api/topics")
    rt = pd.read_csv(P / "review_topics.csv")
    check("H", "Tổng các chủ đề + chưa xếp = số đánh giá tiêu cực", int(neg.sum()), sum(x["n_reviews"] for x in tp["topics"]) + tp["n_unassigned"])
    check("H", "Mọi đánh giá được gán chủ đề đều là đánh giá 1–2 sao", True, bool(rt.review_id.isin(df.review_id[neg]).all()))
    cnt = rt.topic_id.value_counts()
    check("H", "Số đánh giá từng chủ đề (tệp review_topics / API #9)", True,
          all(int(cnt.get(x["topic_id"], 0)) == x["n_reviews"] for x in tp["topics"]))

    # ---------------- I. chỉ số mô hình
    pr = pd.read_csv(P / "predictions.csv")
    te = pr[pr.split == "test"]
    Pm = te[["p1", "p2", "p3", "p4", "p5"]].to_numpy()
    s_pred = np.argmax(np.c_[Pm[:, 0] + Pm[:, 1], Pm[:, 2], Pm[:, 3] + Pm[:, 4]], axis=1)
    s_true = np.where(te.score <= 2, 0, np.where(te.score == 3, 1, 2))
    mm = get(a.base, "/api/model/metrics")
    sel = next(m for m in mm["models"] if m["model"] == mm["selected"])
    check("I", "Số đánh giá tập kiểm tra (API #11 / predictions.csv)", int(mm["split"]["test"]), len(te))
    check("I", "F1-macro 3 lớp tính lại từ predictions.csv", round(f1_score(s_true, s_pred, average="macro"), 4), sel["f1_macro3"], tol=0.002)
    check("I", "MAE số sao tính lại", round(float((te.score - te.pred_star).abs().mean()), 4), sel["mae"], tol=0.002)
    check("I", "predictions.csv = đúng tập kiểm tra, mọi review_id có trong dữ liệu sạch", f"{int(mm['split']['test'])} dòng, 0 mã lạ",
          f"{len(pr)} dòng, {int((~pr.review_id.isin(df.review_id)).sum())} mã lạ")

    # ---------------- J. bằng chứng trợ lý AI
    if cache:
        ai = json.load(open(cache, encoding="utf-8"))
        ver = meta["dataset_version"]
        mine_ai = {k: v for k, v in ai.items() if k.endswith("|" + ver)}
        ids = set(df.review_id)
        byp = df.set_index("review_id").product_id
        tmap = rt.set_index("review_id").topic_id
        tot = bad = 0
        for key, v in mine_ai.items():
            scope, oid, _ = key.split("|")
            for c in v.get("causes", []):
                for e in c.get("evidence_ids", []):
                    tot += 1
                    if e not in ids or (scope == "product" and byp.get(e) != oid) or (scope == "topic" and str(tmap.get(e)) != oid):
                        bad += 1
        check("J", f"Mã bằng chứng tồn tại và đúng sản phẩm/chủ đề ({len(mine_ai)} kết quả AI)", f"{tot}/{tot}", f"{tot - bad}/{tot}", ok=bad == 0)

    # ---------------- K. một sản phẩm cụ thể
    top = get(a.base, "/api/products", risk="high", page_size=5)["items"]
    if top:
        pid = top[0]["product_id"]
        x = df[df.product_id == pid]; yx = pd.PeriodIndex(x.year_month, freq="M")
        a1 = x[(yx > end - 3) & (yx <= end)].score.mean(); a0 = x[(yx > end - 6) & (yx <= end - 3)].score.mean()
        check("K", f"Sản phẩm đứng đầu danh sách rủi ro ({pid}): điểm 3 tháng trước → gần nhất",
              f"{a0:.2f} → {a1:.2f}", f"{top[0]['avg_prev_3m']:.2f} → {top[0]['avg_3m']:.2f}",
              ok=abs(a0 - top[0]["avg_prev_3m"]) < 0.005 and abs(a1 - top[0]["avg_3m"]) < 0.005)
        pred = post(a.base, "/api/predict", {"text": "The coffee arrived stale and the box was crushed. Very disappointed.", "product_id": pid})
        check("K", "Tự nhập dự đoán kèm mã sản phẩm trả đúng số liệu sản phẩm", f"{len(x)} đánh giá, TB {x.score.mean():.2f}",
              f"{pred['product']['n_reviews']} đánh giá, TB {pred['product']['avg_score']:.2f}",
              ok=pred["product"]["n_reviews"] == len(x) and abs(pred["product"]["avg_score"] - x.score.mean()) < 0.005)

    kind = "full" if len(df) > 300_000 else "sample"
    ok = sum(r[-1] in ("Đạt", "Ghi nhận") for r in ROWS)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    f = out / f"data_audit_{kind}_{dt.date.today():%Y%m%d}.md"
    L = [f"# Đối chiếu số liệu độc lập – bộ {'đầy đủ' if kind == 'full' else 'mẫu'} ({dt.datetime.now():%d/%m/%Y %H:%M})", "",
         f"Dữ liệu: {meta['file_name']} – {len(df):,} đánh giá sạch".replace(",", ".") + f", phiên bản `{meta['dataset_version']}`; API: {a.base}.",
         "Cột “Tính lại” được tính trực tiếp từ tệp trong data/processed bằng pandas (không gọi mã backend); cột “Hệ thống” là kết quả API "
         "hoặc tệp kết quả của pipeline. “Ghi nhận”: không phải lỗi, nêu số đo để biết mức ảnh hưởng.", "",
         f"**Kết quả: {ok}/{len(ROWS)} kiểm tra đạt** ({sum(r[-1] == 'Ghi nhận' for r in ROWS)} mục ghi nhận).", "",
         "| Nhóm | Kiểm tra | Tính lại | Hệ thống | Kết quả |", "|---|---|---|---|---|"]
    L += ["| " + " | ".join(c.replace("|", "\\|") for c in r) + " |" for r in ROWS]
    f.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{ok}/{len(ROWS)} kiểm tra đạt – biên bản: {f}")
    for r in ROWS:
        if r[-1] not in ("Đạt", "Ghi nhận"):
            print("  SAI:", r)


if __name__ == "__main__":
    main()
