import math

import altair as alt
import streamlit as st


def bsc_capacity(p):
    """Return BSC capacity in bit per channel use."""
    if not 0 <= p <= 1:
        raise ValueError("p must be between 0 and 1")
    if p == 0 or p == 1:
        return 1.0
    capacity = 1.0 + p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p)
    # Floating-point rounding can put a value near zero below zero.
    return max(0.0, capacity)


def cascade(p, n):
    """Return the flip probability after n identical, independent BSCs."""
    if not 0 <= p <= 1 or not isinstance(n, int) or n < 1:
        raise ValueError("p must be in [0, 1] and n must be a positive integer")
    equivalent_p = 0.0
    for _ in range(n):
        # The output is flipped when exactly one of the two stages flips.
        equivalent_p = equivalent_p * (1.0 - p) + (1.0 - equivalent_p) * p
    return equivalent_p


def awgn_capacity(W, snr_db):
    """Return capacity in kbit/s for bandwidth W in kHz."""
    if W < 0:
        raise ValueError("W must be nonnegative")
    snr = 10.0 ** (snr_db / 10.0)
    return W * math.log1p(snr) / math.log(2.0)


def capacity_chart(p, n, capacity):
    curve = [
        {"p": single_p, "capacity": bsc_capacity(cascade(single_p, n))}
        for single_p in (index / 200 for index in range(201))
    ]
    axes = alt.Chart().encode(
        x=alt.X("p:Q", title="单级错误概率 p", scale=alt.Scale(domain=[0, 1])),
        y=alt.Y("capacity:Q", title="容量（bit/次信道使用）", scale=alt.Scale(domain=[0, 1])),
    )
    line = axes.mark_line(color="#087F83", strokeWidth=3).encode(
        order="p:Q",
    )
    point = axes.mark_point(filled=True, color="#C2412D", size=145, opacity=1).encode(
        tooltip=[
            alt.Tooltip("p:Q", title="单级错误概率 p", format=".2f"),
            alt.Tooltip("capacity:Q", title="容量（bit/次信道使用）", format=".3f"),
        ],
    )
    return alt.layer(
        line.properties(data=alt.Data(values=curve)),
        point.properties(data=alt.Data(values=[{"p": p, "capacity": capacity}])),
    ).properties(height=355)


def render_bsc():
    st.title("二进制对称信道")
    st.sidebar.header("信道参数")
    p = st.sidebar.slider("单级错误概率 p", 0.0, 1.0, 0.10, 0.01, format="%.2f")
    n = st.sidebar.slider("串联级数 n", 1, 10, 2)
    equivalent_p = cascade(p, n)
    capacity = bsc_capacity(equivalent_p)
    capacity_column, probability_column = st.columns(2)
    capacity_column.metric("容量（bit/次信道使用）", f"{capacity:.3f}")
    probability_column.metric("等效错误概率", f"{equivalent_p:.3f}")
    st.subheader(f"{n} 级串联的容量曲线")
    st.altair_chart(capacity_chart(p, n, capacity), width="stretch")
    st.caption("各级独立。累计翻转奇数次才会改变输出。红点对应当前的单级错误概率与容量。")


def render_awgn():
    st.title("高斯信道")
    st.sidebar.header("信道参数")
    bandwidth = st.sidebar.slider("带宽 W（kHz）", 0.1, 20.0, 3.3, 0.1, format="%.1f")
    snr_db = st.sidebar.slider("信噪比（dB）", -10, 40, 20)
    st.metric("容量（kbit/s）", f"{awgn_capacity(bandwidth, snr_db):.3f}")
    st.latex(r"C = W \log_2\left(1 + 10^{\mathrm{SNR}_{\mathrm{dB}}/10}\right)")
    st.caption("保持信噪比不变时，带宽加倍，容量也加倍。")


if __name__ == "__main__":
    st.set_page_config(page_title="信道容量演示", layout="wide")
    st.navigation([
        st.Page(render_bsc, title="A · 二进制对称信道", default=True),
        st.Page(render_awgn, title="B · 高斯信道", url_path="awgn"),
    ]).run()
