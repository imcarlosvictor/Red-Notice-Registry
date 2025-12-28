import os
import csv
from rednotice.modules.scrapers.rcmp_scraper import RcmpScraper
from rednotice.modules.scrapers.interpol_scraper import InterpolScraper
from rednotice.modules.scrapers.fbi_scraper import FbiScraper


DIRECTORY_PATH = os.path.abspath(os.path.dirname(__file__))
RAW_PROFILE_EXTRACT_CSV = os.path.abspath(os.path.join(DIRECTORY_PATH, './data_extracts/raw_profile_extracts.csv'))

def main():
    csv_header_list = [
            'Name',
            'Alias',
            'Sex',
            'Height (cm)',
            'Weight (kg)',
            'Eyes',
            'Hair',
            'Distinguishing Marks',
            'Nationality',
            'Date of Birth',
            'Place of Birth',
            'Charges',
            'Wanted By',
            'Status',
            'Publication',
            'Last Modified',
            'Reward',
            'Details',
            'Caution',
            'Remarks',
            'Images',
            'Link',
        ]

    # open CSV and assign headers
    with open(RAW_PROFILE_EXTRACT_CSV, 'w') as file:
        dw = csv.DictWriter(file, delimiter=',', fieldnames=csv_header_list)
        dw.writeheader()

    rcmp = RcmpScraper()
    interpol = InterpolScraper()
    fbi = FbiScraper()

    rcmp.extract_profile_data()
    interpol.extract_profile_data()
    fbi.extract_profile_data()


    if __name__ == '__main__':
        main()