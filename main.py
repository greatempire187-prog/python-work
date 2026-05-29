#!/usr/bin/env python3
"""Entry point for the Banking Transaction Analyzer CLI."""
import argparse
import logging
import sys
from pathlib import Path

from analyzer import TransactionProcessor
from config import settings


def setup_logging(log_path: Path, level=logging.INFO):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_path, encoding="utf8"),
        ],
    )


def build_parser():
    p = argparse.ArgumentParser(description="Banking Transaction Analyzer")
    p.add_argument("file", help="Path to transactions CSV")
    p.add_argument("--workers", type=int, default=settings.WORKERS, help="Worker thread count")
    p.add_argument("--report", default=str(settings.SUMMARY_PATH), help="Summary JSON output")
    p.add_argument("--fraud", default=str(settings.FRAUD_PATH), help="Fraud JSON output")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    setup_logging(Path(settings.LOG_FILE))
    logger = logging.getLogger(__name__)
    logger.info("Starting processing %s", args.file)

    proc = TransactionProcessor(config={})
    proc.process_file(args.file, report_path=args.report, fraud_path=args.fraud, workers=args.workers)


if __name__ == "__main__":
    main()
"""Entry point for the Banking Transaction Analyzer."""
import argparse
from analyzer.processor import TransactionProcessor
from config.settings import load_config


def build_argparser():
    p = argparse.ArgumentParser(description="Banking Transaction Analyzer")
    p.add_argument("--input", required=True, help="Path to transactions CSV")
    p.add_argument("--report", default="reports/summary.json", help="Summary report output")
    p.add_argument("--fraud", default="reports/fraud.json", help="Fraud report output")
    p.add_argument("--workers", type=int, default=4, help="Worker threads for processing")
    return p


def main():
    args = build_argparser().parse_args()
    cfg = load_config()
    processor = TransactionProcessor(cfg)
    processor.process_file(args.input, report_path=args.report, fraud_path=args.fraud, workers=args.workers)


if __name__ == "__main__":
    main()
