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
import itertools


# In[ ]:


raw_dir = os.path.join(os.getcwd(), 'Seamless') #raw source files
clean_dir = os.path.join(os.getcwd(), 'cleaned')  #cleaned files

try:
    os.makedirs(clean_dir)
except:
    pass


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


def extract_location(data_frame):
    """
    Extract city, state, and country from 'Location' or 'Address' column.
    Handles flexible input formats and special metropolitan area cases.

    Parameters:
        data_frame (DataFrame): The Pandas DataFrame to process.

    Returns:
        DataFrame: The modified DataFrame with City_l, State_l, and Country_l columns added.
    """
    # Ensure 'Address' column exists if only 'Contact Location' is present
    if 'Address' not in data_frame.columns:
        if 'Contact Location' in data_frame.columns:
            data_frame['Address'] = data_frame['Contact Location']

    # Prefer 'Location' if present; fallback to 'Address'
    source_col = None
    if 'Location' in data_frame.columns:
        source_col = 'Location'
    elif 'Address' in data_frame.columns:
        source_col = 'Address'
    else:
        return data_frame  # Nothing to extract from

    # Initialize columns
    data_frame['City_l'] = ''
    data_frame['State_l'] = ''
    data_frame['Country_l'] = ''

    # Special mappings
    location_mapping = {
        'Los Angeles Metropolitan Area': {'City_l': 'Los Angeles', 'State_l': 'California', 'Country_l': 'United States'},
        'Greater Chicago Area': {'City_l': 'Chicago', 'State_l': 'Illinois', 'Country_l': 'United States'},
        # Add more mappings as needed
    }

    # Process each row
    for i, location in data_frame[source_col].items():
        if isinstance(location, str):
            location = location.strip()

            # Special mapping
            if location in location_mapping:
                mapped = location_mapping[location]
                data_frame.at[i, 'City_l'] = mapped['City_l']
                data_frame.at[i, 'State_l'] = mapped['State_l']
                data_frame.at[i, 'Country_l'] = mapped['Country_l']
                continue

            # Split pattern
            parts = [p.strip() for p in location.split(',') if p.strip()]
            if len(parts) == 3:
                data_frame.at[i, 'City_l'], data_frame.at[i, 'State_l'], data_frame.at[i, 'Country_l'] = parts
            elif len(parts) == 2:
                data_frame.at[i, 'City_l'], data_frame.at[i, 'Country_l'] = parts
            elif any(usa in location.upper() for usa in ['US', 'USA', 'UNITED STATES OF AMERICA']):
                data_frame.at[i, 'Country_l'] = 'United States'
            else:
                data_frame.at[i, 'Country_l'] = location
        else:
            data_frame.at[i, 'Country_l'] = None

    # Strip whitespace
    data_frame['City_l'] = data_frame['City_l'].str.strip()
    data_frame['State_l'] = data_frame['State_l'].str.strip()
    data_frame['Country_l'] = data_frame['Country_l'].str.strip()

    return data_frame


# In[ ]:


# Define a mapping of old column names to new column names using a list of old names
column_mapping = {
    ('fname', 'firstname.1'): 'First Name',
    ('lname', 'lastname.1'): 'Last Name',
    ('title', 'Jobtitle'): 'Title',
    ('seniority',): 'Seniority',
    ('email1',): 'Email',
 #   ('emailstatus', 'emailquality'): 'Email Status',
    ('phone', 'firstphone', 'contactphone1'): 'Phone',
    ('email1validation', 'emailstatus1'): 'Email Status',
    ('employees','headcount', 'Company Staff Count', '#Employees', 'company employee count','Company size'): 'Employees',
    ('industry', 'industry2', 'industries','companyindustry', 'Profession-Name'): 'Industry',
    ('Contact LI Profile URL', 'Person Linkedin Url', 'Personal Linkedin Url','Linkedin'): 'Person Linkedin Url',
    ('company', 'companyname'): 'Company',
    ('Contact Location',): 'Address',
    ('country','Contact Country'): 'Country',
    ('state', 'Contact State', 'Mailing-Address-State'): 'State',
    ('city','Contact City', 'Mailing-Address-City'): 'City',
    ('website','webpage','url'): 'Website',
    #('companycountry','Company Country'): 'Company Country',
    #('Company Linkedin Url','Company LI Profile URL','Company linkedIn'): 'Company Linkedin Url',
    ('Lead Source',): 'Lead Source',
    #('Seg', 'Segment'): 'Seg',
    ('datecreated',): 'Date Created',
    # ('contact location',): 'Location'
    #('datemodified',): 'Date Modified'
}

def map_column_name(old_name, mapping):
    old_name_temp = old_name.replace('-', '').replace('_', '').replace(' ', '').lower()
    for old_names, new_name in mapping.items():
        for name in old_names:
            if name.replace('-', '').replace('_', '').replace(' ', '').lower() == old_name_temp:
                return new_name
    return old_name

def process_columns(df, mapping):
    """
    Selects and processes columns from a DataFrame based on a specified mapping.
    - If multiple columns map to 'Industry', their values will be concatenated into one 'Industry' column, separated by a comma.
    - Other columns will retain the first available mapped column.
    """
    # Extract original column names before renaming
    original_columns = df.columns.tolist()

    # Reverse mapping: Find which original columns correspond to which new names
    reverse_mapping = {}
    for old_names, new_col in mapping.items():
        for old_name in old_names:
            clean_old_name = old_name.replace('-', '').replace('_', '').replace(' ', '').lower()
            for col in original_columns:
                if col.replace('-', '').replace('_', '').replace(' ', '').lower() == clean_old_name:
                    reverse_mapping[col] = new_col

    # Debugging: Print the reverse mapping
    print("Reverse Mapping:", reverse_mapping)

    # Initialize a dictionary to store final processed data
    selected_data = {}

    # Extract unique target column names
    target_cols = list(set(mapping.values()))

    for col in target_cols:
        if col == 'Industry':
            # Find all columns that should be merged into 'Industry'
            industry_cols = [orig_col for orig_col, new_col in reverse_mapping.items() if new_col == 'Industry']

            # Debugging: Print identified industry columns
            print("Identified Industry Columns:", industry_cols)

            # Select existing columns from DataFrame
            existing_cols = [c for c in industry_cols if c in df.columns]

            # Debugging: Print actual existing columns
            print("Existing Industry Columns in df:", existing_cols)

            # Concatenate values, separating them by ', '
            if existing_cols:
                selected_data[col] = df[existing_cols].astype(str).apply(lambda row: ', '.join(row.dropna().str.strip().unique()), axis=1)
            else:
                selected_data[col] = [None] * len(df)
        else:
            # For other columns, use the first available mapped column
            mapped_cols = [orig_col for orig_col, new_col in reverse_mapping.items() if new_col == col]
            existing_cols = [c for c in mapped_cols if c in df.columns]
            if existing_cols:
                selected_data[col] = df[existing_cols[0]]  # Take the first mapped column
            else:
                selected_data[col] = [None] * len(df)

    # Create the final DataFrame
    selected_df = pd.DataFrame(selected_data)
    return selected_df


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


    return (email, phone)


# In[ ]:


def process_df(df, src):
    col = "Date Imported"
    if col in df.columns:
        col_index = df.columns.get_loc(col)
        df = df.iloc[:, :col_index + 1]

    df = add_file_timestamp(df, src)

    df = process_columns(df, column_mapping)

    df = extract_location(df)

    base_name = os.path.splitext(os.path.basename(src))[0]  # e.g. "Fsm Gmo 1_Rizwan"
    if "_" in base_name:
        source_file, resource = base_name.rsplit("_", 1)
    else:
        source_file, resource = base_name, ""

    df["Source File Name"] = source_file.strip()
    df["Resource"] = resource.strip()

    col_order = ['First Name', 'Last Name','Title', 'Seniority','Industry', 'Employees',  
                 'Email', 'Email Status', 
                 'Phone', 
                 'Person Linkedin Url', 'Company', 'Website', 'Address',
                 'Country','State', 'City', 
                 'Lead Source','Date Created', 'Contact ID',
                 'Source File Name', 'Resource']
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

    df['Country'] = df.apply(
        lambda row: row['Country_l'] if pd.isnull(row['Country']) or row['Country'] == '' else row['Country'], 
        axis=1
    )

    df['City'] = df.apply(
        lambda row: row['City_l'] if pd.isnull(row['City']) or row['City'] == '' else row['City'], 
        axis=1
    )

    df['State'] = df.apply(
        lambda row: row['State_l'] if pd.isnull(row['State']) or row['State'] == '' else row['State'], 
        axis=1
    )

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


    df.dropna(subset=['Email', 'Phone','Person Linkedin Url'], how='all', inplace=True)

    df['Lead Source'] = 'Seamless'
    df['Contact ID'] = df.apply(create_contactid, axis=1)
    df = df[[c for c in col_order if c in df.columns]]


    return df


# In[ ]:


def load_data(file_path):
    """
    Load data from an Excel or CSV file into a Pandas DataFrame,
    forcing all columns to text and fixing scientific-notation numbers.
    """

    _, ext = os.path.splitext(file_path)
    df = None

    # --- CSV Loader ---
    if ext.lower() == '.csv':
        encodings = ['utf-8', 'latin1', 'iso-8859-1']
        for enc in encodings:
            try:
                df = pd.read_csv(
                    file_path,
                    dtype=str,                # all text
                    skip_blank_lines=True,
                    encoding=enc,
                    keep_default_na=False,   # prevent NaN
                    low_memory=False,
                    header=0
                ).dropna(how='all')
                break
            except UnicodeDecodeError:
                continue

    # --- Excel Loader ---
    elif ext.lower() in ['.xls', '.xlsx']:
        df = pd.read_excel(
            file_path,
            dtype=str,
            keep_default_na=False
        ).dropna(how='all')

    else:
        raise ValueError("Unsupported file format. Only CSV and Excel are supported.")

    if df is None:
        raise ValueError(f"Failed to load file: {file_path}")

    # ✅ Step 1: Identify potential phone/number columns
    phone_like_cols = [col for col in df.columns if 'phone' in col.lower() or 'contact' in col.lower()]

    # ✅ Step 2: Fix scientific notation (3.93E+11 → 393000000000)
    for col in phone_like_cols:
        df[col] = df[col].apply(lambda x: fix_scientific_notation(x))

    return df


def fix_scientific_notation(value):
    """
    Fix Excel-exported scientific notation numbers that look like 3.93E+11.
    Preserves all digits as a string.
    """
    try:
        if isinstance(value, str):
            # Already a clean string (e.g. '+14151234567' or '212.492.4217')
            return value.strip()

        if isinstance(value, (int, float)):
            # Convert float or int to string without scientific notation
            s = format(value, 'f')  # normal float format
            s = s.rstrip('0').rstrip('.') if '.' in s else s
            return s

        return str(value).strip()

    except Exception:
        return str(value)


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

