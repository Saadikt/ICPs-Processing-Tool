#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import os
import pandas as pd
import os
import shutil
from datetime import datetime
import phonenumbers
from phonenumbers import geocoder, timezone, carrier
import re
import numpy as np
from tqdm import tqdm
import html


# In[ ]:


raw_dir = os.path.join(os.getcwd(), 'LinkedIn')
clean_dir = os.path.join(os.getcwd(), 'cleaned')

try:
    os.makedirs(clean_dir)
except:
    pass


# In[ ]:


def add_lead_source(df):
    """
    Add a Lead Source column to the DataFrame and fill it with 'Seamless' 
    where the 'Seamless Username' column is present.
    """
    if 'Seamless Username' in df.columns:
        df['Lead Source'] = 'Seamless'

    elif 'Apollo Contact Id' in df.columns:
        df['Lead Source'] = 'Apollo'

    elif 'lic_id' in df.columns:
        df['Lead Source'] = 'FLDB'
        df['Country'] = 'United States'
        # Replace NaN values with empty string in 'Mailing-Address-Area-Code'
        df.loc[:, 'Mailing-Address-Area-Code'] = df['Mailing-Address-Area-Code'].fillna('').astype(str).str.rstrip('.0')

        # Remove NaN values from 'Mailing-Address-Phone-Extension'
        df.loc[:, 'Mailing-Address-Phone-Extension'] = df['Mailing-Address-Phone-Extension'].fillna('').astype(str).str.rstrip('.0')

        # Combine values from selected columns using the separator
        separator_area_number = '-'  # Separator between Area Code and Phone Number
        separator_number_extension = ' ext'  # Separator between Phone Number and Extension
        df['Phone'] = df[['Mailing-Address-Area-Code', 'Mailing-Address-Phone-Number', 'Mailing-Address-Phone-Extension']].astype(str).apply(lambda row: separator_area_number.join(filter(None, row[:2])) + separator_number_extension + row[2] if row[2] else separator_area_number.join(filter(None, row[:2])), axis=1)


    elif 'email_first' in df.columns:
        df['Lead Source'] = 'GMO'
        # Store original city value for Address column
        if 'city' in df.columns:
            df['_Original_City'] = df['city']
        df.rename(columns={'city': 'Location'}, inplace=True)


        # Note: GMO doesn't have 'Location' column, only 'city'


    elif 'Company Crunchbase Url' in df.columns:
        df['Lead Source'] = 'Skrapp'
        # Store original location value for Address column
        if 'Location' in df.columns:
            df['_Original_Location'] = df['Location']
        # Note: Skrapp doesn't have 'city' column, only 'Location'

    elif 'GetProspect id' in df.columns:
        df['Lead Source'] = 'GP'

    else:
        df['Lead Source'] = 'Sales Navigator'


    return df


# In[ ]:


def add_file_timestamp(data_frame, file_path):
    """
    Add a 'Date Created' column to the DataFrame with the current processing timestamp.

    Parameters:
        data_frame (DataFrame): The Pandas DataFrame to be modified.
        file_path (str): The path to the CSV file (used for reference only).

    Returns:
        DataFrame: The modified DataFrame with the new timestamp column added.
    """
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M")

    if 'Date Created' not in data_frame.columns:
        data_frame['Date Created'] = current_time
    else:
        # Overwrite or update existing values with current timestamp
        data_frame['Date Created'] = current_time

    return data_frame


# In[ ]:


import re
import pandas as pd

def extract_location(data_frame):
    """
    Enhanced location parser that properly handles international formats,
    metropolitan areas, and UK 'Greater ___ Area' patterns.
    """
    if 'Location' not in data_frame.columns:
        return data_frame

    # Initialize columns
    data_frame['City'] = ''
    data_frame['State'] = ''
    data_frame['Country'] = ''

    # US states mapping
    us_states = {
        'al': 'Alabama', 'ak': 'Alaska', 'az': 'Arizona', 'ar': 'Arkansas',
        'ca': 'California', 'co': 'Colorado', 'ct': 'Connecticut', 'de': 'Delaware',
        'fl': 'Florida', 'ga': 'Georgia', 'hi': 'Hawaii', 'id': 'Idaho',
        'il': 'Illinois', 'in': 'Indiana', 'ia': 'Iowa', 'ks': 'Kansas',
        'ky': 'Kentucky', 'la': 'Louisiana', 'me': 'Maine', 'md': 'Maryland',
        'ma': 'Massachusetts', 'mi': 'Michigan', 'mn': 'Minnesota', 'ms': 'Mississippi',
        'mo': 'Missouri', 'mt': 'Montana', 'ne': 'Nebraska', 'nv': 'Nevada',
        'nh': 'New Hampshire', 'nj': 'New Jersey', 'nm': 'New Mexico', 'ny': 'New York',
        'nc': 'North Carolina', 'nd': 'North Dakota', 'oh': 'Ohio', 'ok': 'Oklahoma',
        'or': 'Oregon', 'pa': 'Pennsylvania', 'ri': 'Rhode Island', 'sc': 'South Carolina',
        'sd': 'South Dakota', 'tn': 'Tennessee', 'tx': 'Texas', 'ut': 'Utah',
        'vt': 'Vermont', 'va': 'Virginia', 'wa': 'Washington', 'wv': 'West Virginia',
        'wi': 'Wisconsin', 'wy': 'Wyoming',
        # Full names
        'alabama': 'Alabama', 'alaska': 'Alaska', 'arizona': 'Arizona', 'arkansas': 'Arkansas',
        'california': 'California', 'colorado': 'Colorado', 'connecticut': 'Connecticut',
        'delaware': 'Delaware', 'florida': 'Florida', 'georgia': 'Georgia', 'hawaii': 'Hawaii',
        'idaho': 'Idaho', 'illinois': 'Illinois', 'indiana': 'Indiana', 'iowa': 'Iowa',
        'kansas': 'Kansas', 'kentucky': 'Kentucky', 'louisiana': 'Louisiana', 'maine': 'Maine',
        'maryland': 'Maryland', 'massachusetts': 'Massachusetts', 'michigan': 'Michigan',
        'minnesota': 'Minnesota', 'mississippi': 'Mississippi', 'missouri': 'Missouri',
        'montana': 'Montana', 'nebraska': 'Nebraska', 'nevada': 'Nevada',
        'new hampshire': 'New Hampshire', 'new jersey': 'New Jersey', 'new mexico': 'New Mexico',
        'new york': 'New York', 'north carolina': 'North Carolina', 'north dakota': 'North Dakota',
        'ohio': 'Ohio', 'oklahoma': 'Oklahoma', 'oregon': 'Oregon', 'pennsylvania': 'Pennsylvania',
        'rhode island': 'Rhode Island', 'south carolina': 'South Carolina',
        'south dakota': 'South Dakota', 'tennessee': 'Tennessee', 'texas': 'Texas', 'utah': 'Utah',
        'vermont': 'Vermont', 'virginia': 'Virginia', 'washington': 'Washington',
        'west virginia': 'West Virginia', 'wisconsin': 'Wisconsin', 'wyoming': 'Wyoming'
    }

    # Country mapping
    country_mapping = {
        'united states': 'United States', 'us': 'United States', 'usa': 'United States',
        'united kingdom': 'United Kingdom', 'uk': 'United Kingdom',
        'england': 'United Kingdom', 'scotland': 'United Kingdom',
        'wales': 'United Kingdom', 'northern ireland': 'United Kingdom',
        'canada': 'Canada', 'germany': 'Germany', 'france': 'France',
        'spain': 'Spain', 'italy': 'Italy', 'ireland': 'Ireland',
        'netherlands': 'Netherlands', 'belgium': 'Belgium',
        'south africa': 'South Africa', 'egypt': 'Egypt',
        'united arab emirates': 'United Arab Emirates', 'uae': 'United Arab Emirates',
        'singapore': 'Singapore', 'cyprus': 'Cyprus', 'brazil': 'Brazil',
        'india': 'India', 'china': 'China', 'trinidad and tobago': 'Trinidad and Tobago',
        'gambia': 'The Gambia', 'hong kong': 'China', 'hong kong sar': 'China'
    }

    # UK regions that go in State field
    uk_regions = {
        'england', 'scotland', 'wales', 'northern ireland',
        'east midlands', 'west midlands', 'yorkshire', 'london',
        'south east', 'south west', 'east of england',
        'north west', 'north east', 'greater london'
    }

    # Canadian provinces mapping
    canadian_provinces = {
        'ontario', 'quebec', 'british columbia', 'alberta', 'manitoba', 'saskatchewan',
        'nova scotia', 'new brunswick', 'newfoundland and labrador', 'prince edward island',
        'yukon', 'northwest territories', 'nunavut'
    }

    # Special metropolitan area mappings
    metro_area_mappings = {
        # Canada
        'greater ottawa': ('Canada', 'Ontario'),
        'greater vancouver': ('Canada', 'British Columbia'),
        'greater montreal': ('Canada', 'Quebec'),
        'greater toronto': ('Canada', 'Ontario'),
        'greater calgary': ('Canada', 'Alberta'),
        'greater edmonton': ('Canada', 'Alberta'),
        'greater winnipeg': ('Canada', 'Manitoba'),
        'greater halifax': ('Canada', 'Nova Scotia'),
        'greater victoria': ('Canada', 'British Columbia'),
        'greater quebec city': ('Canada', 'Quebec'),
        'greater saskatoon': ('Canada', 'Saskatchewan'),
        'greater st. john\'s': ('Canada', 'Newfoundland and Labrador'),
        'greater moncton': ('Canada', 'New Brunswick'),
        'greater sudbury': ('Canada', 'Ontario'),
        'greater kelowna': ('Canada', 'British Columbia'),
        'greater guelph': ('Canada', 'Ontario'),
        'greater sherbrooke': ('Canada', 'Quebec'),
        'greater trois-rivieres': ('Canada', 'Quebec'),
        'greater saguenay': ('Canada', 'Quebec'),
        'greater barrie': ('Canada', 'Ontario'),
        'greater hamilton': ('Canada', 'Ontario'),
        'greater kitchener': ('Canada', 'Ontario'),
        'greater oshawa': ('Canada', 'Ontario'),
        'greater windsor': ('Canada', 'Ontario'),
        'greater st-catharines': ('Canada', 'Ontario'),

        #US
        'greater philadelphia': ('United States', 'Pennsylvania'),
        'greater fort wayne': ('United States', 'Indiana'),
        'greater indianapolis': ('United States', 'Indiana'),
        'south bend-mishawaka region': ('United States', 'Indiana'),
        'greater st. louis': ('United States', 'Missouri'),
        'greater new orleans region': ('United States', 'Louisiana'),
        'greater idaho falls': ('United States', 'Idaho'),
        'sioux city region': ('United States', 'Iowa'),
        'greater hartford': ('United States', 'Connecticut'),
        'metropolitan fresno': ('United States', 'California'),
        'metro jacksonville': ('United States', 'Florida'),
        'dallas-fort worth metroplex': ('United States', 'Texas'),
        'charlotte metro': ('United States', 'North Carolina'),
        'fargo-moorhead': ('United States', 'North Dakota / Minnesota'),
        'maui': ('United States', 'Hawaii'),
        'fargo-moorhead': ('United States', 'North Dakota / Minnesota'),
        'charlotte metro': ('United States', 'North Carolina'),
        'dallas-fort worth metroplex': ('United States', 'Texas'),

        # UK
        'belfast': ('United Kingdom', 'Northern Ireland'),
        'greater london': ('United Kingdom', 'England'),
        'greater manchester': ('United Kingdom', 'England'),
        'greater birmingham': ('United Kingdom', 'England'),
        'greater liverpool': ('United Kingdom', 'England'),
        'greater glasgow': ('United Kingdom', 'Scotland'),
        'greater edinburgh': ('United Kingdom', 'Scotland'),
        'greater cardiff': ('United Kingdom', 'Wales'),
        'greater swansea': ('United Kingdom', 'Wales'),
        'greater newport': ('United Kingdom', 'Wales'),
        'greater aberdeen': ('United Kingdom', 'Scotland'),
        'greater dundee': ('United Kingdom', 'Scotland'),
        'greater nottingham': ('United Kingdom', 'England')
    }

    for idx, location in data_frame['Location'].items():
        if not isinstance(location, str) or not location.strip():
            continue

        loc = location.strip()
        if loc.startswith('"') and loc.endswith('"'):
            loc = loc[1:-1]
        lower_loc = loc.lower()

        # 🔹 NEW HANDLER: Generic UK "Greater ___ Area" and "___ Area" cases
        if re.match(r'^(greater\s+.+(\s+area|\s+region)?|.+\s+(area|region))$', lower_loc):
            city_name = re.sub(r'(?i)^(greater\s+|the\s+)?', '', loc)
            city_name = re.sub(r'(?i)\s+area$', '', city_name).strip()
            data_frame.at[idx, 'City'] = city_name
            data_frame.at[idx, 'Country'] = 'United Kingdom'
            data_frame.at[idx, 'State'] = 'England'
            continue

        # Handle metropolitan area patterns first
        metro_matched = False
        for metro_pattern, (country, state) in metro_area_mappings.items():
            if metro_pattern in lower_loc:
                data_frame.at[idx, 'Country'] = country
                data_frame.at[idx, 'State'] = state
                if 'greater' in lower_loc:
                    city_name = loc.replace('Greater ', '').split(' Metropolitan')[0].split(' Area')[0]
                    data_frame.at[idx, 'City'] = city_name
                else:
                    data_frame.at[idx, 'City'] = loc
                metro_matched = True
                break
        if metro_matched:
            continue

        # Handle special US/Canada metro areas
        if 'canada metropolitan area' in lower_loc:
            data_frame.at[idx, 'Country'] = 'Canada'
            data_frame.at[idx, 'State'] = 'Ontario'
            data_frame.at[idx, 'City'] = 'London'
            continue
        if 'massachusetts metropolitan area' in lower_loc:
            data_frame.at[idx, 'Country'] = 'United States'
            data_frame.at[idx, 'State'] = 'Massachusetts'
            data_frame.at[idx, 'City'] = 'Springfield'
            continue
        if 'illinois area' in lower_loc or 'illinois metropolitan area' in lower_loc:
            data_frame.at[idx, 'Country'] = 'United States'
            data_frame.at[idx, 'State'] = 'Illinois'
            if 'greater bloomington' in lower_loc:
                data_frame.at[idx, 'City'] = 'Greater Bloomington'
            elif 'springfield' in lower_loc:
                data_frame.at[idx, 'City'] = 'Springfield'
            else:
                data_frame.at[idx, 'City'] = loc
            continue
        if 'indiana metropolitan area' in lower_loc:
            data_frame.at[idx, 'Country'] = 'United States'
            data_frame.at[idx, 'State'] = 'Indiana'
            data_frame.at[idx, 'City'] = 'Lafayette'
            continue
        if 'kansas metropolitan area' in lower_loc:
            data_frame.at[idx, 'Country'] = 'United States'
            data_frame.at[idx, 'State'] = 'Kansas'
            data_frame.at[idx, 'City'] = 'Wichita'
            continue
        if 'nebraska metropolitan area' in lower_loc:
            data_frame.at[idx, 'Country'] = 'United States'
            data_frame.at[idx, 'State'] = 'Nebraska'
            data_frame.at[idx, 'City'] = 'Lincoln'
            continue
        if 'louisiana metropolitan area' in lower_loc:
            data_frame.at[idx, 'Country'] = 'United States'
            data_frame.at[idx, 'State'] = 'Louisiana'
            data_frame.at[idx, 'City'] = 'Lafayette'
            continue
        if 'maine metropolitan area' in lower_loc:
            data_frame.at[idx, 'Country'] = 'United States'
            data_frame.at[idx, 'State'] = 'Maine'
            data_frame.at[idx, 'City'] = 'Portland'
            continue

        # Handle "The Gambia"
        if lower_loc == 'the gambia':
            data_frame.at[idx, 'Country'] = 'The Gambia'
            continue

        # Handle Trinidad and Tobago
        if 'trinidad and tobago' in lower_loc:
            data_frame.at[idx, 'Country'] = 'Trinidad and Tobago'
            if 'port of spain' in lower_loc:
                data_frame.at[idx, 'City'] = 'Port Of Spain'
            continue

        # Handle Hong Kong
        if 'hong kong' in lower_loc:
            data_frame.at[idx, 'Country'] = 'China'
            data_frame.at[idx, 'State'] = 'Hong Kong SAR'
            data_frame.at[idx, 'City'] = 'Hong Kong'
            continue

        # 1. Country-only
        if lower_loc in country_mapping:
            data_frame.at[idx, 'Country'] = country_mapping[lower_loc]
            if lower_loc in uk_regions:
                data_frame.at[idx, 'State'] = loc.title()
            continue

        # 2. Comma-separated formats
        if ', ' in loc:
            parts = [part.strip() for part in loc.split(', ')]
            num_parts = len(parts)
            if num_parts == 3:
                data_frame.at[idx, 'City'] = parts[0]
                region_lower = parts[1].lower()
                country_lower = parts[2].lower()
                if region_lower in uk_regions:
                    data_frame.at[idx, 'State'] = parts[1]
                elif region_lower in us_states:
                    data_frame.at[idx, 'State'] = us_states[region_lower]
                elif region_lower in canadian_provinces:
                    data_frame.at[idx, 'State'] = parts[1].title()
                else:
                    data_frame.at[idx, 'State'] = parts[1]
                data_frame.at[idx, 'Country'] = country_mapping.get(country_lower, parts[2])
            elif num_parts == 2:
                part1, part2 = parts
                p1, p2 = part1.lower(), part2.lower()
                if p2 in country_mapping:
                    data_frame.at[idx, 'Country'] = country_mapping[p2]
                    if p1 in uk_regions:
                        data_frame.at[idx, 'State'] = part1
                    elif p1 in canadian_provinces:
                        data_frame.at[idx, 'State'] = part1.title()
                    else:
                        data_frame.at[idx, 'City'] = part1
                elif p2 in us_states:
                    data_frame.at[idx, 'City'] = part1
                    data_frame.at[idx, 'State'] = us_states[p2]
                    data_frame.at[idx, 'Country'] = 'United States'
                elif p2 in uk_regions:
                    data_frame.at[idx, 'City'] = part1
                    data_frame.at[idx, 'State'] = part2
                    data_frame.at[idx, 'Country'] = 'United Kingdom'
                elif p2 in canadian_provinces:
                    data_frame.at[idx, 'City'] = part1
                    data_frame.at[idx, 'State'] = part2.title()
                    data_frame.at[idx, 'Country'] = 'Canada'
                else:
                    data_frame.at[idx, 'City'] = part1
                    data_frame.at[idx, 'State'] = part2
                    if any(us_state in lower_loc for us_state in ['california', 'texas', 'new york', 'florida']):
                        data_frame.at[idx, 'Country'] = 'United States'
                    elif any(uk_region in lower_loc for uk_region in ['england', 'scotland', 'wales']):
                        data_frame.at[idx, 'Country'] = 'United Kingdom'
                    elif any(province in lower_loc for province in ['ontario', 'quebec', 'british columbia']):
                        data_frame.at[idx, 'Country'] = 'Canada'
            elif num_parts > 3:
                data_frame.at[idx, 'City'] = parts[0]
                data_frame.at[idx, 'Country'] = parts[-1]
                data_frame.at[idx, 'State'] = ', '.join(parts[1:-1])

        # 3. Single/area formats
        else:
            area_match = re.match(
                r'^(Greater\s+)?(.+?)(\s+(Metropolitan\s+Area|Area|Metro(politan)?\s+Area|Region))?$',
                loc, re.IGNORECASE
            )
            if area_match:
                area_name = area_match.group(2).strip()
                area_lower = area_name.lower()
                if area_lower in uk_regions:
                    data_frame.at[idx, 'State'] = area_name
                    data_frame.at[idx, 'Country'] = 'United Kingdom'
                elif area_lower in us_states:
                    data_frame.at[idx, 'State'] = us_states[area_lower]
                    data_frame.at[idx, 'Country'] = 'United States'
                elif area_lower in canadian_provinces:
                    data_frame.at[idx, 'State'] = area_name.title()
                    data_frame.at[idx, 'Country'] = 'Canada'
                elif area_lower in country_mapping:
                    data_frame.at[idx, 'Country'] = country_mapping[area_lower]
                else:
                    data_frame.at[idx, 'City'] = loc
                    if any(us_city in lower_loc for us_city in ['boston', 'chicago', 'los angeles', 'new york']):
                        data_frame.at[idx, 'Country'] = 'United States'
                    elif any(uk_city in lower_loc for uk_city in ['london', 'manchester', 'birmingham', 'glasgow']):
                        data_frame.at[idx, 'Country'] = 'United Kingdom'
                    elif any(canadian_city in lower_loc for canadian_city in ['ottawa', 'vancouver', 'toronto', 'montreal']):
                        data_frame.at[idx, 'Country'] = 'Canada'
            else:
                if lower_loc in uk_regions:
                    data_frame.at[idx, 'State'] = loc
                    data_frame.at[idx, 'Country'] = 'United Kingdom'
                elif lower_loc in us_states:
                    data_frame.at[idx, 'State'] = us_states[lower_loc]
                    data_frame.at[idx, 'Country'] = 'United States'
                elif lower_loc in canadian_provinces:
                    data_frame.at[idx, 'State'] = loc.title()
                    data_frame.at[idx, 'Country'] = 'Canada'
                elif lower_loc in country_mapping:
                    data_frame.at[idx, 'Country'] = country_mapping[lower_loc]
                else:
                    data_frame.at[idx, 'City'] = loc

    return data_frame


# In[ ]:


# Define a mapping of old column names to new column names using a list of old names
column_mapping = {
    ('fname', 'firstname'): 'First Name',
    ('lname', 'lastname'): 'Last Name',
    ('title', 'Jobtitle'): 'Title',
    ('seniority',): 'Seniority',
    ('email','primaryemail', 'emailfirst'): 'Email',
    # ('quality',): 'Quality',
    ('emailstatus', 'emailquality'): 'Email Status',
    ('phone',): 'Phone',
    ('company_phone'): 'Phone2',
    ('employees','headcount', 'Company Staff Count', '#Employees', 'company employee count','Company size'): 'Employees',
    ('industry', 'industries','Company Industry', 'Profession-Name'): 'Industry',
    ('Contact LI Profile URL', 'Person Linkedin Url', 'Personal Linkedin Url','Linkedin'): 'Person Linkedin Url',
    ('company', 'companyname'): 'Company',
    ('country','Contact Country'): 'Country',
    ('state', 'Contact State', 'Mailing-Address-State'): 'State',
    ('city','Contact City', 'Mailing-Address-City'): 'City',
    ('website','webpage','url', 'Company Website'): 'Website',
    #('companycountry','Company Country'): 'Company Country',
    #('Company Linkedin Url','Company LI Profile URL','Company linkedIn'): 'Company Linkedin Url',
    ('ApolloContactId', 'Profile ID', 'GetProspect id', 'linkedin_id'): 'DB Contact Id',
    ('ApolloAccountId',): 'Apollo Account Id',
    ('Lead Source',): 'Lead Source',
    #('Seg', 'Segment'): 'Seg',
    ('datecreated', 'Created at', 'created_date'): 'Date Created',
    ('_Original_City',): 'Original City',  # Add mapping for original city (GMO)
    ('_Original_Location',): 'Original Location'  # Add mapping for original location (Skrapp)
    #('datemodified',): 'Date Modified'
}


# Function to map old names to new names, accounting for case insensitivity and replacing '-' and '_' with space
def map_column_name(old_name, mapping):
    old_name_temp = old_name.replace('-', '').replace('_', '').replace(' ','').lower()  # Replace '-' and '_' with space
    #print(old_name_temp)
    for old_names, new_name in mapping.items():
        for name in old_names:
            if name.replace('-', '').replace('_', '').replace(' ','').lower() == old_name_temp:
                #print('new', new_name, 'old', old_name)
                return new_name
    #print('old', old_name)
    return old_name

def process_columns(df, mapping):
    """
    Select columns from a DataFrame based on a specified list of column names.

    Parameters:
        df (pd.DataFrame): The DataFrame from which to select columns.
        cols (list): A list of column names to select.

    Returns:
        pd.DataFrame: A DataFrame containing only the selected columns from df.
    """
    df = df.rename(columns=lambda x: map_column_name(x, mapping))

    cols = []
    for _, new_cols in mapping.items():
        cols.append(new_cols)

    #print(cols)
    #print(df.columns)
    valid_cols = [col for col in cols if col in df.columns]
    df = df[valid_cols]
    # Create a dictionary to store the selected columns
    selected_data = {}

    # Iterate over each column name
    for col in cols:
        # Check if the column exists in df
        if col in df.columns:
            # If it exists, add it to the dictionary
            selected_data[col] = df[col]
        else:
            # If it doesn't exist, add None as placeholder values
            selected_data[col] = [None] * len(df)

    # Create a DataFrame from the dictionary
    selected_df = pd.DataFrame(selected_data)

    return selected_df


# In[ ]:


def create_address_column(df):
    """
    Create Address column using original raw values:
    - For GMO: Use the original 'city' column value
    - For Skrapp: Use the original 'Location' column value
    """
    df['Address'] = ''

    # For GMO source - use original city value
    gmo_mask = df['Lead Source'] == 'GMO'
    if gmo_mask.any() and 'Original City' in df.columns:
        df.loc[gmo_mask, 'Address'] = df.loc[gmo_mask, 'Original City'].fillna('')

    # For Skrapp source - use original Location value  
    skrapp_mask = df['Lead Source'] == 'Skrapp'
    if skrapp_mask.any() and 'Original Location' in df.columns:
        df.loc[skrapp_mask, 'Address'] = df.loc[skrapp_mask, 'Original Location'].fillna('')

    return df


# In[ ]:


phone_columns = ['Phone', 'Phone2']

def get_first_non_empty(row):
    """ Returns the first non-empty value from the specified phone columns. """
    for col in phone_columns:
        if col in row.index:  # Ensure column exists in the row
            value = row[col]  
            if pd.notna(value) and str(value).strip():  # Convert to string before using strip()
                return str(value).strip()  # Ensure return value is a string
    return '' 


# In[ ]:


# Define a function to clean names
def clean_name(name):
    if isinstance(name, str):
        cleaned_name = html.unescape(name)
        # Remove special sequence '&#39;' from the beginning or end of names
        cleaned_name = re.sub(r'^&#39;|&#39;$', '', cleaned_name)
        cleaned_name = re.sub(r'^2i|2i$', '', cleaned_name)
        # Regular expression to keep only alphabets, numbers, hyphens, and apostrophes
        cleaned_name = re.sub(r'[^a-zA-Z0\-\'\s]', '', cleaned_name)
        # Capitalize the cleaned name
        cleaned_name = cleaned_name.capitalize()
        # Regular expression to capitalize the second part of hyphenated names
        cleaned_name = re.sub(r'(?<=-)([a-zA-Z])', lambda x: x.group(1).upper(), cleaned_name)
        # Regular expression to capitalize the letter after apostrophes
        cleaned_name = re.sub(r'(?<=\')([a-zA-Z])', lambda x: x.group(1).upper(), cleaned_name)
        # Regular expression to capitalize the letter after apostrophes
        cleaned_name = re.sub(r'(?<=\ )([a-zA-Z])', lambda x: x.group(1).upper(), cleaned_name)
        # Remove leading and trailing apostrophes or hyphens
        cleaned_name = cleaned_name.strip('\'-')
        return cleaned_name
    else:
        return name


# In[ ]:


def float_to_string(number):
    if pd.isna(number):  # check for NaN
        return ''
    if isinstance(number, float):
        number = int(number)  # convert float to int
    return str(number)  # convert to string

def add_apostrophe_if_numeric(string):
    try:
        if isinstance(string, str):
            if string.isdigit() or (string.startswith('+') and string[1:].isdigit()):
                return "'" + string
        elif isinstance(string, (int, float)) and not np.isnan(string):
            return "'" + str(int(string))
    except (ValueError, TypeError):
        pass
    return string

def clean_num(number):
    # Convert float to string if necessary
    number = float_to_string(number)

    # Remove numbers after "ext" or "x"
    number_parts = re.split(r'ext|x', number, flags=re.IGNORECASE)
    number = number_parts[0]

    # Remove all non-numeric characters except '+'
    number = re.sub(r'[^+\d]', '', number)

    # Remove leading zeros if present
    number = number.lstrip('0')

    # Reconstruct the number if extension is present
    if len(number_parts) == 2:
        ext = re.sub(r'\D', '', number_parts[1])[:6]  # Extract extension, keep only digits, and limit to 6 characters
        number += 'ext' + ext

    return number

def to_e164_format(number):
    try:
        if not number:
            return np.nan
        if not isinstance(number, str):
            number = str(number)
        if not number.startswith('+'):
            parsed = phonenumbers.parse(number, 'US')
        else:
            parsed = phonenumbers.parse(number)
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except phonenumbers.NumberParseException:
        return number
    return number


# In[ ]:


def create_contactid(row):
    email = row['Email'] if pd.notna(row['Email']) else ''
    phone = row['Phone'] if pd.notna(row['Phone']) else ''

    # Determine the contact based on priority
    contact = phone

    return (email, contact)


# In[ ]:


def process_df(df, src):


    df = add_lead_source(df)

    df = extract_location(df)

    df = process_columns(df, column_mapping)

    df['Phone'] = df.apply(get_first_non_empty, axis=1)

    df = add_file_timestamp(df, src)

    df = process_columns(df, column_mapping)

    # Create Address column for GMO and Skrapp using their original raw values
    df = create_address_column(df)

    base_name = os.path.splitext(os.path.basename(src))[0]  # e.g. "FSM GMO 1_Rizwan"
    parts = base_name.split("_")

    if len(parts) > 1:
        source_file = "_".join(parts[:-1])  # "FSM GMO 1"
        resource = parts[-1]                # "Rizwan"
    else:
        source_file = base_name
        resource = ""

    df["Source File Name"] = source_file.strip()
    df["Resource"] = resource.strip()

    # Update column order to include Address
    col_order = ['First Name', 'Last Name','Title', 'Seniority','Industry','Employees', 
                 'Email',  'Email Status', 'Phone', 
                 'Person Linkedin Url', 'Company', 'Website',
                 'Country', 'State', 'City', 'Address',
                 'DB Contact Id', 'Lead Source','Date Created', 'Contact ID', 'Source File Name', 'Resource']

    state_mapping = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California',
    'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia',
    'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa',
    'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
    'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri',
    'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire', 'NJ': 'New Jersey',
    'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio',
    'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina',
    'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
    'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming'}

    df['Email'] = df['Email'].astype(str).str.strip().str.lower()

    df['City'] = df['City'].str.title()
    df['State'] = df['State'].replace(state_mapping)

    # Apply the cleaning function to each value in the First Name and Last Name columns
    df['First Name'] = df['First Name'].apply(clean_name)
    df['Last Name'] = df['Last Name'].apply(clean_name)

        # Apply Phone Cleaning functions
    df['Phone'] = (
        df['Phone']
    .apply(float_to_string)
    .apply(clean_num)
    .apply(to_e164_format)
    .apply(add_apostrophe_if_numeric)
)

    df.sort_values(by='Date Created', ascending=False, inplace=True)
    df.dropna(subset=['Email', 'Phone'], how='all', inplace=True)
    df.drop_duplicates(subset=['Email', 'Phone'], inplace=True)

    df['Contact ID'] = df.apply(create_contactid, axis=1)

    # Remove temporary columns if they exist
    if 'Original City' in df.columns:
        df = df.drop('Original City', axis=1)
    if 'Original Location' in df.columns:
        df = df.drop('Original Location', axis=1)

    df = df[[c for c in col_order if c in df.columns]]

    return df


# In[ ]:


def load_data(file_path, preset=True):
    """
    Load data from an Excel or CSV file into a Pandas DataFrame.

    Parameters:
        file_path (str): The path to the Excel or CSV file.

    Returns:
        DataFrame: A Pandas DataFrame containing the data from the file, or None if loading fails.
    """
    # Get the file extension
    _, file_extension = os.path.splitext(file_path)

    df = None  # Initialize DataFrame

    # Load data based on the file extension
    if file_extension.lower() == '.csv':
        encodings_to_try = ['utf-8', 'latin1', 'iso-8859-1']
        for encoding in encodings_to_try:
            try:
                df = pd.read_csv(file_path, skip_blank_lines=True, encoding=encoding).dropna(how='all')
                break  # Stop trying encodings if reading succeeds
            except UnicodeDecodeError as e:
                print(f"Failed to read {file_path} with encoding {encoding}: {e}")

        if df is None:
            print(f"Unable to read {file_path} with any of the specified encodings.")
    elif file_extension.lower() == '.xlsx':
        try:
            df = pd.read_excel(file_path).dropna(how='all')
        except Exception as e:
            print(f"Failed to read {file_path}: {e}")
    else:
        raise ValueError("Unsupported file format. Only CSV and Excel files are supported.")

    return df


# In[ ]:


csv_files = [file for file in os.listdir(raw_dir) if file.endswith('.csv') or file.endswith('.xlsx')]
for csv in tqdm(csv_files):
    src = os.path.join(raw_dir, csv)
    dst = os.path.join(clean_dir)
    df = load_data(src)
    df = process_df(df, src)

    filename, extension = os.path.splitext(csv)
    new_filename = f"{filename}.csv"
    df.to_csv(os.path.join(dst, new_filename), index=False)
    print(f"Saved cleaned file: {os.path.join(dst, new_filename)}")

