import csv
import time
import httpx
from selectolax.parser import HTMLParser


class RcmpScraper:
    def get_profiles(self):
        fugitive_profile_links = set()
        URL = 'https://www.rcmp-grc.gc.ca/en/wanted'
        response = httpx.get(URL)
        html = HTMLParser(response.text)

        profile_link = html.css('a.text-neutral')
        for link in profile_link:
            fugitive_profile_links.add(link.attributes['href'])

        return fugitive_profile_links

    def extract_profile_data(self):
        print('------------------------------------')
        print('Extracting RCMP Fugitives...')
        print('------------------------------------')
        fugitive_profile_extracts = []
        fugitive_profiles = self.get_profiles()
        current_profile_count = 1
        for profile in fugitive_profiles:
            print(f'Extracting {current_profile_count} of {len(fugitive_profiles)} RCMP Profiles')
            URL = f'https://www.rcmp-grc.gc.ca/en/{profile}'
            # print(URL)
            response = httpx.get(URL)
            html = HTMLParser(response.text)

            # Extracts
            name = html.css_first('h1.page-header').text()
            alias = ''
            sex = ''
            height = ''
            weight = ''
            eyes = ''
            hair = ''
            distinguishing_marks = ''
            nationality = ''
            date_of_birth = ''
            place_of_birth = ''
            charges = html.css('ul.list-group li.list-group-item') # list of charges
            charges = [ charge.text() for charge in charges ]
            wanted_by = 'rcmp'
            status = 'wanted'
            publication = ''
            last_modified = html.css_first('time').text()
            reward = ''
            details = html.css('div.col-md-9 p') # description[1].text()
            details = details[1].text()
            details_cleaned = details.replace('\xa0', ' ')
            caution = ''
            remarks = ''
            image = html.css_first('img.img-responsive').attributes['src']
            image = 'https://www.rcmp-grc.gc.ca' + image
            link = URL
            # To determine the value associtaed with the extracted list, split the sentence into
            # words, and assign the value to the right variable with the first word
            personal_details = html.css('ul.list-unstyled li')
            for detail_list in personal_details:
                description_list = detail_list.text().split()
                if description_list[0] == 'Aliases:':
                    alias = description_list[1:]
                elif description_list[0] == 'Sex:':
                    sex = description_list[1:]
                elif description_list[0] == 'Born:':
                    date_of_birth = description_list[1:]
                elif description_list[0] == 'Place':
                    place_of_birth = description_list[3:]
                elif description_list[0] == 'Eye':
                    eyes = description_list[2:]
                elif description_list[0] == 'Hair':
                    hair = description_list[2:]
                elif description_list[0] == 'Height:':
                    height = description_list[1:]
                elif description_list[0] == 'Weight:':
                    weight = description_list[1:]
                elif description_list[0] == 'Tattoos:':
                    pass
                elif description_list[0] == 'Scars:':
                    scars = description_list[1:]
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
            # Restructure sentence for height and weight
            profile_values = [ ''.join(text) for text in profile_values ]
            # Clean alias values
            profile_values[1] = profile_values[1].replace('/', ' / ')
            profile_values[1] = profile_values[1].replace(',', ', ')
            profile_values_clean = ''
            for text in profile_values[1]:
                if text.isupper():
                    profile_values_clean = profile_values_clean + ' ' + text.capitalize()
                else:
                    profile_values_clean += text
            profile_values[1] = profile_values_clean

            self.clean_data(profile_values)
            self.save_to_csv(profile_values)
            current_profile_count += 1

    def clean_data(self, profile_val):
        # --------------- HEIGHT ---------------
        height_in_cm_reversed  = profile_val[3][-1:-6:-1]
        profile_val[3] = height_in_cm_reversed[-1:1:-1]
        if profile_val[3] != '':
            profile_val[3] = int(profile_val[3]) # INT field
        else:
            profile_val[3] = 0

        # --------------- WEIGHT ---------------
        profile_val[4] = profile_val[4][7:-2]
        if profile_val[4] != '':
            profile_val[4] = int(profile_val[4]) # INT field
        else:
            profile_val[4] = 0

        # --------------- DATE OF BIRTH ---------------
        pos = len(profile_val[9]) - 4
        new_date_value = profile_val[9][:pos] + ' ' + profile_val[9][pos:]
        profile_val[9] = new_date_value

        for i in range(0, len(profile_val) - 2):
            if type(profile_val[i]) == str:
                profile_val[i] = profile_val[i].lower()

    def save_to_csv(self, profile_data):
        with open(RAW_PROFILE_EXTRACT_CSV, 'a', newline='') as file:
            writer = csv.writer(file, delimiter=',')
            writer.writerow(profile_data)