import argparse
from src.license_manager import generate_key, get_machine_id


def main():
    """Generates license keys from the command line."""
    parser = argparse.ArgumentParser(description="Generate a software license key.")
    
    parser.add_argument("-id", "--machine-id", required=True, help="The machine ID to bind the license to.")
    parser.add_argument("-t", "--type", choices=['standard', 'lifetime'], default='standard', help="The type of license to generate.")
    parser.add_argument("-y", "--years", type=int, default=0, help="Number of years the license is valid for.")
    parser.add_argument("-m", "--months", type=int, default=0, help="Number of months the license is valid for.")
    parser.add_argument("-d", "--days", type=int, default=0, help="Number of days the license is valid for.")
    parser.add_argument("-H", "--hours", type=int, default=0, help="Number of hours the license is valid for.")

    args = parser.parse_args()

    # If no duration is specified for a standard license, default to 1 year.
    is_default_duration = all(v == 0 for v in [args.years, args.months, args.days, args.hours])
    if args.type == 'standard' and is_default_duration:
        args.years = 1
        print("No duration specified for standard license, defaulting to 1 year.")

    new_key = generate_key(
        machine_id=args.machine_id,
        license_type=args.type,
        years=args.years,
        months=args.months,
        days=args.days,
        hours=args.hours
    )

    print("\n--- Generated License Key ---")
    print(new_key)
    print("---------------------------\n")


if __name__ == "__main__":
    # Example of how to get the machine ID to use with the script
    print("Hint: To generate a key, you need a machine ID.")
    print(f"The machine ID for this machine is: {get_machine_id()}")
    print("Use the --machine-id argument to pass it to the script.\n")
    print("Example Usage (long arguments):")
    print("  python generator.py --machine-id YOUR_MACHINE_ID --years 1 --months 6")
    print("\nExample Usage (short arguments):")
    print("  python generator.py -id YOUR_MACHINE_ID -y 1 -m 6 -d 10 -H 5")
    print("  python generator.py -id YOUR_MACHINE_ID -t lifetime")
    print("------------------------------------------------------------------\n")
    main()