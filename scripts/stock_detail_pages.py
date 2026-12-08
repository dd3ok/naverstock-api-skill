#!/usr/bin/env python3
"""Fetch stock-detail subpage payloads such as news, disclosures, IR, and investor stats."""

from __future__ import annotations

import argparse
import re
from typing import Any

from naverstock_api import (
    bounded_int,
    build_path,
    emit_output,
    normalize_item_code,
    render_json,
    request_json,
    validate_page_cursor,
)


INVEST_RESOURCES = {
    "trade": "stock-trade",
    "investor-rank": "stock-investor-rank",
    "invest-rate": "stock-invest-rate",
    "investor-age": "stock-investor-age",
    "floor": "stock-floor",
}

ETF_DETAIL_TYPES = {
    "base": "ETFBase",
    "dividend": "ETFDividend",
    "dividend-hist": "ETFDividendHist",
    "component": "ETFComponent",
    "theme": "ETFTheme",
    "flow-sum": "ETFSumFlow",
    "flow-day": "ETFSumFlowDayList",
    "flow-week": "ETFSumFlowWeekList",
}


def _numeric_article_id(value: str) -> str:
    clean = value.strip()
    if not clean.isascii() or not clean.isdigit() or not 1 <= len(clean) <= 30:
        raise argparse.ArgumentTypeError("article-id must contain 1-30 digits")
    return clean


_IR_ARTICLE_ID = re.compile(r"^(?:(?:BOARD|PLAN)?[0-9]{1,30})$")


def _ir_article_id(value: str) -> str:
    clean = value.strip().upper()
    if not _IR_ARTICLE_ID.fullmatch(clean):
        raise argparse.ArgumentTypeError(
            "article-id must be a numeric ID or an observed BOARD/PLAN ID"
        )
    return clean


def _one_based_page(value: str) -> int:
    try:
        return bounded_int(value, name="page", minimum=1, maximum=10_000)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def fetch_price(args: argparse.Namespace) -> Any:
    return request_json(f"/api/domestic/detail/{normalize_item_code(args.code)}/price")


def fetch_price_snapshot(args: argparse.Namespace) -> Any:
    return request_json(f"/api/stockSecurity/items/v2/domestic/{normalize_item_code(args.code)}/price-snapshot")


def _bounded_int(name: str, minimum: int, maximum: int) -> Any:
    def parse(value: str) -> int:
        try:
            return bounded_int(value, name=name, minimum=minimum, maximum=maximum)
        except ValueError as exc:
            raise argparse.ArgumentTypeError(str(exc)) from exc

    return parse


def fetch_daily_prices_v2(args: argparse.Namespace) -> Any:
    return request_json(build_path(
        f"/api/stockSecurity/items/v2/domestic/{normalize_item_code(args.code)}/daily-prices",
        {"size": args.size, "cursor": args.cursor},
    ))


def fetch_daily_prices_paged(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/stockSecurity/items/v2/domestic/{normalize_item_code(args.code)}/daily-prices/paged",
            {"index": args.index, "size": args.size},
        )
    )


def fetch_order_book_v2(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/stockSecurity/items/v2/domestic/{normalize_item_code(args.code)}/order-book",
            {"depth": args.depth},
        )
    )


def fetch_broker_trades_v2(args: argparse.Namespace) -> Any:
    return request_json(
        f"/api/stockSecurity/items/v2/domestic/{normalize_item_code(args.code)}/broker-trades"
    )


def fetch_investor_trend_v2(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/stockSecurity/investor-trend/v2/domestic/{normalize_item_code(args.code)}",
            {"exchangeType": args.exchange_type, "size": args.size, "cursor": args.cursor},
        )
    )


def fetch_investor_trend_paged(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/stockSecurity/investor-trend/v2/domestic/{normalize_item_code(args.code)}/paged",
            {"exchangeType": args.exchange_type, "index": args.index, "size": args.size},
        )
    )


def fetch_earning_calls(args: argparse.Namespace) -> Any:
    return request_json(
        f"/api/stockSecurity/earning-calls/v1/{normalize_item_code(args.code)}"
    )


def fetch_hoga(args: argparse.Namespace) -> Any:
    return request_json(f"/api/domestic/detail/{normalize_item_code(args.code)}/hoga")


def fetch_sise_day(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/domestic/detail/{normalize_item_code(args.code)}/siseDay",
            {"pageSize": args.page_size, "bizdate": args.bizdate},
        )
    )


def fetch_sise_tick(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/domestic/detail/{normalize_item_code(args.code)}/siseTick",
            {"startIdx": args.start_idx, "pageSize": args.page_size},
        )
    )


def fetch_trend(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/domestic/detail/{normalize_item_code(args.code)}/trend",
            {"tradeType": args.trade_type, "startIdx": args.start_idx, "pageSize": args.page_size},
        )
    )


def fetch_trader_info(args: argparse.Namespace) -> Any:
    return request_json(f"/api/domestic/detail/{normalize_item_code(args.code)}/traderInfo")


def fetch_chart(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/securityFe/api/fchart/domestic/stock/{normalize_item_code(args.code)}",
            {"periodType": args.period_type, "range": args.range},
        )
    )


def fetch_chart_prices(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            f"/api/securityService/chart/domestic/item/{normalize_item_code(args.code)}",
            {"periodType": args.period_type, "range": args.range},
        )
    )


def fetch_news(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            "/api/domestic/detail/news",
            {"itemCode": normalize_item_code(args.code), "page": args.page, "pageSize": args.page_size},
        )
    )


def fetch_research(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            "/api/stockSecurity/researches/v2/company",
            {
                "itemCodes": normalize_item_code(args.code),
                "index": args.page - 1,
                "size": args.size,
            },
        )
    )


def fetch_notice(args: argparse.Namespace) -> Any:
    params: dict[str, Any] = {
        "itemCode": normalize_item_code(args.code),
        "startIdx": args.start_idx,
        "pageSize": args.page_size,
    }
    if args.cause_code:
        params["causeCode"] = args.cause_code
    return request_json(build_path("/api/domestic/detail/notice", params))


def fetch_ir(args: argparse.Namespace) -> Any:
    return request_json(
        build_path(
            "/api/domestic/detail/ir",
            {"itemCode": normalize_item_code(args.code), "startIdx": args.start_idx, "pageSize": args.page_size},
        )
    )


def fetch_ir_detail(args: argparse.Namespace) -> Any:
    return request_json(f"/api/domestic/detail/ir/{normalize_item_code(args.code)}/{args.article_id}")


def fetch_invest_poll(args: argparse.Namespace) -> Any:
    return request_json(f"/api/stockDomestic/invest-info/poll/statistics/{normalize_item_code(args.code)}")


def fetch_invest_resource(args: argparse.Namespace) -> Any:
    params = {
        "item_code": normalize_item_code(args.code),
        "stock_exchange_type": args.stock_exchange_type,
        "statDate": args.stat_date,
        "size": args.size,
        "groupBy": args.group_by,
        "sortBy": args.sort_by,
    }
    return request_json(build_path(f"/api/myasset/resources/invest/{INVEST_RESOURCES[args.resource]}", params))


def fetch_finance_menu(args: argparse.Namespace) -> Any:
    return request_json(f"/api/stockSecurity/finances/v1/domestic/{normalize_item_code(args.code)}/menu-info")


def fetch_finance_esg(args: argparse.Namespace) -> Any:
    return request_json(f"/api/stockSecurity/finances/v1/domestic/{normalize_item_code(args.code)}/esg")


def fetch_etf_detail(args: argparse.Namespace) -> Any:
    code = normalize_item_code(args.code)
    endpoint = ETF_DETAIL_TYPES[args.detail_type]
    params: dict[str, Any] = {}
    if args.detail_type in {"dividend-hist", "component"}:
        params = {"startIdx": args.start_idx, "pageSize": args.page_size}
    elif args.detail_type in {"flow-day", "flow-week"}:
        params = {"count": args.count}
    return request_json(build_path(f"/api/domestic/detail/{code}/{endpoint}", params))


def add_code(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--code", required=True,
        help="Six-character domestic item code, e.g. 005930 or 0193W0 (also accepts A005930)",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    snapshot = sub.add_parser("price-snapshot", help="Current KRX/NXT price snapshot, without flattening")
    snapshot.add_argument("--code", type=normalize_item_code, required=True)
    snapshot.add_argument("--output")
    snapshot.set_defaults(func=fetch_price_snapshot)
    daily_v2 = sub.add_parser("daily-prices-v2", help="Current daily prices with returned opaque cursor")
    daily_v2.add_argument("--code", type=normalize_item_code, required=True)
    daily_v2.add_argument("--size", type=lambda v: bounded_int(v, name="size", minimum=1, maximum=100), default=20)
    daily_v2.add_argument("--cursor", type=validate_page_cursor)
    daily_v2.add_argument("--output")
    daily_v2.set_defaults(func=fetch_daily_prices_v2)

    daily_paged = sub.add_parser("daily-prices-paged", help="Indexed daily prices (v2 paged)")
    daily_paged.add_argument("--code", type=normalize_item_code, required=True)
    daily_paged.add_argument("--index", type=_bounded_int("index", 0, 10_000), default=0)
    daily_paged.add_argument("--size", type=_bounded_int("size", 1, 100), default=20)
    daily_paged.add_argument("--output")
    daily_paged.set_defaults(func=fetch_daily_prices_paged)

    order_book_v2 = sub.add_parser("order-book-v2", help="Current v2 order book")
    order_book_v2.add_argument("--code", type=normalize_item_code, required=True)
    order_book_v2.add_argument("--depth", type=_bounded_int("depth", 1, 20), default=10)
    order_book_v2.add_argument("--output")
    order_book_v2.set_defaults(func=fetch_order_book_v2)

    broker_trades_v2 = sub.add_parser("broker-trades-v2", help="Current v2 broker trades")
    broker_trades_v2.add_argument("--code", type=normalize_item_code, required=True)
    broker_trades_v2.add_argument("--output")
    broker_trades_v2.set_defaults(func=fetch_broker_trades_v2)

    investor_v2 = sub.add_parser("investor-trend-v2", help="Current v2 cursor investor trend")
    investor_v2.add_argument("--code", type=normalize_item_code, required=True)
    investor_v2.add_argument("--exchange-type", choices=("all", "krx", "nxt"), default="all")
    investor_v2.add_argument("--size", type=_bounded_int("size", 1, 100), default=20)
    investor_v2.add_argument("--cursor", type=validate_page_cursor)
    investor_v2.add_argument("--output")
    investor_v2.set_defaults(func=fetch_investor_trend_v2)

    investor_paged = sub.add_parser("investor-trend-paged", help="Current v2 indexed investor trend")
    investor_paged.add_argument("--code", type=normalize_item_code, required=True)
    investor_paged.add_argument("--exchange-type", choices=("all", "krx", "nxt"), default="all")
    investor_paged.add_argument("--index", type=_bounded_int("index", 0, 10_000), default=0)
    investor_paged.add_argument("--size", type=_bounded_int("size", 1, 100), default=10)
    investor_paged.add_argument("--output")
    investor_paged.set_defaults(func=fetch_investor_trend_paged)

    earning_calls = sub.add_parser("earning-calls", help="Domestic stock earning call summary")
    earning_calls.add_argument("--code", type=normalize_item_code, required=True)
    earning_calls.add_argument("--output")
    earning_calls.set_defaults(func=fetch_earning_calls)

    for name, help_text, func in [
        ("price", "Current price payload for the stock price tab", fetch_price),
        ("hoga", "Order book / 호가 payload", fetch_hoga),
        ("trader-info", "Broker trader information", fetch_trader_info),
    ]:
        cmd = sub.add_parser(name, help=help_text)
        add_code(cmd)
        cmd.add_argument("--output")
        cmd.set_defaults(func=func)

    day = sub.add_parser("sise-day", help="Daily price rows")
    add_code(day)
    day.add_argument("--page-size", type=int, default=20)
    day.add_argument("--bizdate")
    day.add_argument("--output")
    day.set_defaults(func=fetch_sise_day)

    tick = sub.add_parser("sise-tick", help="Intraday tick rows")
    add_code(tick)
    tick.add_argument("--start-idx", type=int, default=0)
    tick.add_argument("--page-size", type=int, default=20)
    tick.add_argument("--output")
    tick.set_defaults(func=fetch_sise_tick)

    trend = sub.add_parser("trend", help="Investor trading trend rows")
    add_code(trend)
    trend.add_argument("--trade-type", choices=["KRX", "NXT"], default="KRX")
    trend.add_argument("--start-idx", type=int, default=0)
    trend.add_argument("--page-size", type=int, default=20)
    trend.add_argument("--output")
    trend.set_defaults(func=fetch_trend)

    chart = sub.add_parser("chart", help="Domestic stock fchart payload")
    add_code(chart)
    chart.add_argument("--period-type", default="day")
    chart.add_argument("--range")
    chart.add_argument("--output")
    chart.set_defaults(func=fetch_chart)

    chart_prices = sub.add_parser("chart-prices", help="Domestic stock chart price rows")
    add_code(chart_prices)
    chart_prices.add_argument("--period-type", default="day")
    chart_prices.add_argument("--range")
    chart_prices.add_argument("--output")
    chart_prices.set_defaults(func=fetch_chart_prices)

    news = sub.add_parser("news", help="Stock-specific news clusters")
    add_code(news)
    news.add_argument("--page", type=int, default=1)
    news.add_argument("--page-size", type=int, default=15)
    news.add_argument("--output")
    news.set_defaults(func=fetch_news)

    notice = sub.add_parser("notice", help="Stock disclosures / 공시")
    add_code(notice)
    notice.add_argument("--start-idx", type=int, default=0)
    notice.add_argument("--cause-code", action="append")
    notice.add_argument("--page-size", type=int, default=30)
    notice.add_argument("--output")
    notice.set_defaults(func=fetch_notice)

    ir = sub.add_parser("ir", help="Stock IR list")
    add_code(ir)
    ir.add_argument("--start-idx", type=int, default=0)
    ir.add_argument("--page-size", type=int, default=60)
    ir.add_argument("--output")
    ir.set_defaults(func=fetch_ir)

    ir_detail = sub.add_parser("ir-detail", help="Stock IR detail")
    add_code(ir_detail)
    ir_detail.add_argument("--article-id", type=_ir_article_id, required=True)
    ir_detail.add_argument("--output")
    ir_detail.set_defaults(func=fetch_ir_detail)

    research = sub.add_parser("research", help="Stock-specific research reports")
    add_code(research)
    research.add_argument(
        "--page",
        type=_one_based_page,
        default=1,
        help="One-based page number",
    )
    research.add_argument("--size", type=int, default=16)
    research.add_argument("--output")
    research.set_defaults(func=fetch_research)

    poll = sub.add_parser("invest-poll", help="Aggregate investor poll statistics for a stock")
    add_code(poll)
    poll.add_argument("--output")
    poll.set_defaults(func=fetch_invest_poll)

    resource = sub.add_parser("invest-resource", help="Aggregate investor distribution resources")
    add_code(resource)
    resource.add_argument("resource", choices=sorted(INVEST_RESOURCES))
    resource.add_argument("--stock-exchange-type")
    resource.add_argument("--stat-date")
    resource.add_argument("--size", type=int)
    resource.add_argument("--group-by")
    resource.add_argument("--sort-by")
    resource.add_argument("--output")
    resource.set_defaults(func=fetch_invest_resource)

    finance_menu = sub.add_parser("finance-menu", help="stockSecurity finance menu metadata")
    add_code(finance_menu)
    finance_menu.add_argument("--output")
    finance_menu.set_defaults(func=fetch_finance_menu)

    finance_esg = sub.add_parser("finance-esg", help="stockSecurity finance ESG payload")
    add_code(finance_esg)
    finance_esg.add_argument("--output")
    finance_esg.set_defaults(func=fetch_finance_esg)

    etf = sub.add_parser("etf-detail", help="ETF detail subpage data")
    add_code(etf)
    etf.add_argument("detail_type", choices=sorted(ETF_DETAIL_TYPES))
    etf.add_argument("--start-idx", type=int, default=0)
    etf.add_argument("--page-size", type=int, default=20)
    etf.add_argument("--count", type=int, default=20)
    etf.add_argument("--output")
    etf.set_defaults(func=fetch_etf_detail)

    args = parser.parse_args()
    emit_output(render_json(args.func(args)), args.output)


if __name__ == "__main__":
    main()
