import re
import csv
import time
import httpx
import requests
import pandas as pd
from selectolax.parser import HTMLParser


class FbiScraper:
    def extract_profile_data(self):
        """
        Implements api pagination.
        """
        print('------------------------------------')
        print('Extracting FBI Fugitives...')
        print('------------------------------------')
        current_profile_count = 0
        page = 1
        while True:
            try:
                response = requests.get('https://api.fbi.gov/wanted/v1/list', params={'page': page})
                fbi_data = response.json()
                fbi_data_pd = pd.DataFrame.from_dict(fbi_data)
            except ValueError as e:
                print('#################################')
                print('Decoding JSON has failed')
                print('Restarting scraper in 5 minutes...')
                time.sleep(300)
                print('Restarting...')
                continue

            # Base case
            if current_profile_count == fbi_data['total']:
                break

            print(f"Extracting {current_profile_count} of {fbi_data['total']} FBI Profiles")

            for i in range(0, len(fbi_data_pd['items'])):
                time.sleep(.5)
                height = ''
                if fbi_data_pd['items'][i]['height_min']:
                    height = str(fbi_data_pd['items'][i]['height_min']) + '-' + str(fbi_data_pd['items'][i]['height_max'])
                else:
                    height = str(fbi_data_pd['items'][i]['height_max'])

                name = fbi_data_pd['items'][i]['title']
                alias = fbi_data_pd['items'][i]['aliases']
                sex = fbi_data_pd['items'][i]['sex']
                height = fbi_data_pd['items'][i]['height_max']
                weight = fbi_data_pd['items'][i]['weight']
                eyes = fbi_data_pd['items'][i]['eyes']
                hair = fbi_data_pd['items'][i]['hair']
                distinguishing_marks = fbi_data_pd['items'][i]['scars_and_marks']
                nationality = fbi_data_pd['items'][i]['nationality']
                date_of_birth = fbi_data_pd['items'][i]['dates_of_birth_used']
                place_of_birth = fbi_data_pd['items'][i]['place_of_birth']
                charges = fbi_data_pd['items'][i]['subjects']
                wanted_by = 'FBI'
                status = fbi_data_pd['items'][i]['status']
                publication = fbi_data_pd['items'][i]['publication']
                last_modified = fbi_data_pd['items'][i]['modified']
                reward = fbi_data_pd['items'][i]['reward_max']
                details = fbi_data_pd['items'][i]['details']
                caution = fbi_data_pd['items'][i]['caution']
                remarks = fbi_data_pd['items'][i]['warning_message']
                image =  fbi_data_pd['items'][i]['images'][0]['original']
                link = fbi_data_pd['items'][i]['url']

                profile_values = [
                    name,
                    alias,
                    sex,
                    height,
                    weight,
                    eyes,
                    hair,
                    distinguishing_marks,
                    nationality,
                    date_of_birth,
                    place_of_birth,
                    charges,
                    wanted_by,
                    status,
                    publication, last_modified,
                    reward,
                    details,
                    caution,
                    remarks,
                    image,
                    link,
                ]

                # Convert types to string
                for i, val in enumerate(profile_values):
                    profile_values[i] = str(val)
                    if val == 'na' or val is None:
                        profile_values[i] = ''

                self.clean_data(profile_values)
                self.save_to_csv(profile_values)

                current_profile_count += 1
            page += 1

    def clean_data(self, profile_val):
        # Change all values to lowercase to maintain consistency in database
        for i, val in enumerate(profile_val):
            if val.isalpha():
                profile_val[i] = val.lower()

        # -------------------- ALIAS --------------------
        if profile_val[1]:
            remove_brackets = profile_val[1].replace('[', '')
            remove_brackets = remove_brackets.replace(']', '')
            alias_value_clean = remove_brackets.replace("'", "")
            profile_val[1] = alias_value_clean

        # -------------------- HEIGHT --------------------
        if profile_val[3] == '':
            profile_val[3] = 0

        # convert from inches to cm
        if str(profile_val[3]) or profile_val[3] > 0 :
            profile_val[3] = round(int(profile_val[3]) * 2.54)

        # -------------------- WEIGHT --------------------
        if str(profile_val[4]):
            weight_val = profile_val[4].split()
            for val in weight_val:
                if val.isdigit():
                    conversion_result = int(val) / 2.2046
                    profile_val[4] = round(conversion_result)

        if not (isinstance(profile_val[4], int)):
            profile_val[4] = 0

        # -------------------- DATE OF BIRTH --------------------
        if profile_val[9]:
            remove_brackets = profile_val[11].replace('[', '')
            remove_brackets = remove_brackets.replace(']', '')
            date_of_birth_value_clean = remove_brackets.replace("'", "")
            profile_val[9] = date_of_birth_value_clean

        # -------------------- CHARGES --------------------
        if profile_val[11]:
            remove_brackets = profile_val[11].replace('[', '')
            remove_brackets = remove_brackets.replace(']', '')
            charges_value_clean = remove_brackets.replace("'", "")
            profile_val[11] = charges_value_clean

        # -------------------- CHARGES --------------------
        if profile_val[13] == '':
            profile_val[13] = 'wanted'

        # -------------------- DETAILS --------------------
        # Remove HTML tags
        if profile_val[17]:
            p_tag_details = re.compile(r'<[^>]+>').sub('', profile_val[17])
            profile_val[17] = p_tag_details

    def save_to_csv(self, profile_data):
        with open(RAW_PROFILE_EXTRACT_CSV, 'a', newline='') as file:
            writer = csv.writer(file, delimiter=',')
            writer.writerow(profile_data)