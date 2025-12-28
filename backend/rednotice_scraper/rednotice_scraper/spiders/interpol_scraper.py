import csv
import json
import time
import httpx
import requests
import country_converter as coco
from selectolax.parser import HTMLParser
from deep_translator import GoogleTranslator


class InterpolScraper:
    def get_profiles(self):
        fugitive_id_list = []
        for i in range(0, 346):
            interpol_response = requests.get(f'https://ws-public.interpol.int/notices/v1/red?page={i}')
            interpol_data = json.loads(interpol_response.content)

            # Base case
            if interpol_data['query']['page'] != i:
                return fugitive_id_list

            additional_info_url = 'https://ws-public.interpol.int/notices/v1/red/'
            for i in range(0, len(interpol_data['_embedded']['notices'])):
                entity_id = interpol_data['_embedded']['notices'][i]['entity_id']
                fugitive_id = additional_info_url + entity_id.replace('/','-')
                fugitive_id_list.append(fugitive_id)

        return fugitive_id_list

    def extract_profile_data(self):
        print('------------------------------------')
        print('Extracting Interpol Fugitives...')
        print('------------------------------------')
        # fugitive_profile_extracts = []
        fugitive_id_url = self.get_profiles()
        current_profile_count = 1
        for url in fugitive_id_url:
            print(f'Extracting {current_profile_count} of {len(fugitive_id_url)} Interpol Profiles')
            interpol_response = requests.get(url)
            interpol_data = json.loads(interpol_response.content)
            # Check if a profile consists of images
            try:
                profile_image = ''
                if interpol_data['_links']:
                    if interpol_data['_links']['images']:
                        profile_image = interpol_data['_links']['thumbnail']['href'] if interpol_data['_links']['thumbnail']['href'] else ''
            except:
                print('No image')

            firstname = interpol_data['forename'] if interpol_data['forename'] else ''
            lastname = interpol_data['name'] if interpol_data['name'] else ''

            # Extracts
            name = firstname + ' ' + lastname
            alias = ''
            sex = interpol_data['sex_id'] if interpol_data['sex_id'] else ''
            height = interpol_data['height'] if interpol_data['height'] else ''
            weight = interpol_data['weight'] if interpol_data['weight'] else ''
            eyes = interpol_data['eyes_colors_id'] if interpol_data['eyes_colors_id'] else ''
            hair = interpol_data['hairs_id'] if interpol_data['hairs_id'] else ''
            distinguishing_marks = interpol_data['distinguishing_marks'] if interpol_data['distinguishing_marks'] else ''
            nationality = interpol_data['nationalities'] if interpol_data['nationalities'] else ''
            date_of_birth = interpol_data['date_of_birth'] if interpol_data['date_of_birth'] else ''
            place_of_birth = interpol_data['place_of_birth'] if interpol_data['place_of_birth'] else ''
            charges = interpol_data['arrest_warrants'][0]['charge'] if interpol_data['arrest_warrants'][0]['charge'] else ''
            wanted_by = interpol_data['arrest_warrants'][0]['issuing_country_id'] if interpol_data['arrest_warrants'][0]['issuing_country_id'] else ''
            status = 'wanted'
            publication = ''
            last_modified = ''
            reward = ''
            details = ''
            caution = ''
            remarks = ''
            image = profile_image
            link = ''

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
                publication,
                last_modified,
                reward,
                details,
                caution,
                remarks,
                image,
                link,
            ]

            self.clean_data(profile_values)
            self.save_to_csv(profile_values)
            current_profile_count += 1

    def clean_data(self, profile_val):
        # --------------- SEX ---------------
        if profile_val[2] == 'M':
            profile_val[2] = 'Male'
        elif profile_val[2] == 'F':
            profile_val[2] = 'Female'

        # --------------- HEIGHT ---------------
        if profile_val[3]:
            height = str(profile_val[3]).replace('.','')
            if len(height) == 2:
                height += '0'
        # Convert to INT
        if profile_val[3] != '':
            profile_val[3] = int(height)
        else:
            profile_val[3] = 0

        # --------------- WEIGHT ---------------
        # Convert to INT
        if profile_val[4] != '':
            profile_val[4] = int(profile_val[4])
        else:
            profile_val[4] = 0

        # --------------- EYES ---------------
        if 'BLA' in profile_val[5]:
            profile_val[5] = 'black'
        elif 'BRO' in profile_val[5]:
            profile_val[5] = 'brown'
        elif 'BROH' in profile_val[5]:
            profile_val[5] = 'hazel brown'
        elif 'BROD' in profile_val[5]:
            profile_val[5] = 'brown'
        elif 'BLU' in profile_val[5]:
            profile_val[5] = 'blue'
        else:
            profile_val[5] = ''

        # --------------- HAIR ---------------
        if 'BLA' in profile_val[6]:
            profile_val[6] = 'black'
        elif 'BRO' in profile_val[6]:
            profile_val[6] = 'brown'
        elif 'BROH' in profile_val[6]:
            profile_val[6] = 'brown'
        elif 'BROD' in profile_val[6]:
            profile_val[6] = 'brown'
        elif 'BLU' in profile_val[6]:
            profile_val[6] = 'blue'
        else:
            profile_val[6] = ''

        # --------------- NATIONALITY ---------------
        country_name_list = []
        for country_code in profile_val[8]:
            country = coco.convert(names=country_code, to='name_short')
            country_name_list.append(country)
        profile_val[8] = ', '.join(country_name_list)

        try:
            # --------------- DISTINGUISHING MARKS ---------------
            if profile_val[7]:
                # --------------- PLACE OF BIRTH ---------------
                value_to_translate = profile_val[7]
                profile_val[7] = GoogleTranslator(source='auto', target='english').translate(value_to_translate)

            # --------------- PLACE OF BIRTH ---------------
            if profile_val[10]:
                value_to_translate = profile_val[10]
                profile_val[10] = GoogleTranslator(source='auto', target='english').translate(value_to_translate)

            # --------------- CHARGES ---------------
            if profile_val[11]:
                value_to_translate = profile_val[11]
                profile_val[11] = GoogleTranslator(source='auto', target='english').translate(value_to_translate)
        except:
            print('No description to translate')

        # --------------- WANTED BY ---------------
        countries = profile_val[12].replace('[','')
        countries = countries.replace(']','')
        country_code_list = countries.split(',')

        country_name_list = []
        for country_code in country_code_list:
            country = coco.convert(names=country_code, to='name_short')
            country_name_list.append(country)
        profile_val[12] = ', '.join(country_name_list)

        # Lower case all values
        for i in range(0, len(profile_val) - 2):
            if type(profile_val[i]) == str:
                profile_val[i] = profile_val[i].lower()

    def save_to_csv(self, profile_data):
        with open(RAW_PROFILE_EXTRACT_CSV, 'a', newline='') as file:
            writer = csv.writer(file, delimiter=',')
            writer.writerow(profile_data)