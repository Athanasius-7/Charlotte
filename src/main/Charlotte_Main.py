# Import our libraries.
from Charlotte_Base import base
from models import Cab_Sect, Hart_Sect

# List containing our sections.
base_sect = [Cab_Sect, Hart_Sect]


def main():
    # Scrape both colleges.
    for Base_Sect in base_sect:
        base(Base_Sect)


if __name__ == "__main__":
    main()
