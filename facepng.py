"""Legacy crop-export script replaced by an explicit still-image preview.

No face crops are stored automatically.
"""
import argparse
from main import main


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", help="Local image to preview")
    args = parser.parse_args()
    raise SystemExit(main(["--image", args.image]))
