        0.0005,
        0.01,
        100
    )

    equity = starting_capital * np.cumprod(
        np.concatenate(([1.0], 1 + daily_returns))
    )

    current_value = equity[-1]

    total_return = (
        current_value / starting_capital - 1
    ) * 100

    running_peak = np.maximum.accumulate(equity)

    drawdown = equity / running_peak - 1

    max_drawdown = drawdown.min() * 100

    volatility = np.std(
        daily_returns,
        ddof=1
    )

    sharpe = (
        np.mean(daily_returns) / volatility
    ) * np.sqrt(252) if volatility > 0 else 0.0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Portfolio Value",
        f"${current_value:,.2f}"
    )

    col2.metric(
        "Total Return",
        f"{total_return:.2f}%"
    )

    col3.metric(
        "Sharpe Ratio",
        f"{sharpe:.2f}"
    )

    col4.metric(
        "Maximum Drawdown",
        f"{max_drawdown:.2f}%"
    )

    st.divider()

    st.subheader("Portfolio Equity Curve")

    st.line_chart(
        pd.DataFrame({
            "Portfolio Value": equity
        })
    )

    st.subheader("Portfolio Drawdown")

    st.area_chart(
        pd.DataFrame({
            "Drawdown (%)": drawdown * 100
        })
    )

    st.caption(
        "Hypothetical results. Zero risk-free rate assumed. "
        "Transaction costs excluded."
    )
