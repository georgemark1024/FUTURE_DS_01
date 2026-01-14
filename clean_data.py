import pandas as pd
import datetime

# Load the datasets
orders = pd.read_excel('data/superstore.xls', sheet_name='Orders')
returns = pd.read_excel('data/superstore.xls', sheet_name='Returns')
people = pd.read_excel('data/superstore.xls', sheet_name='People')


# 1. Clean Dates
# Excel dates are days since Dec 30, 1899. We convert the float columns to datetime objects.
# We also handle potential errors if rows are empty or malformed.
def clean_date_strict(value):
    # If it's empty
    if pd.isna(value):
        return None
    
    # If it's a number (Excel serial date like 41587.0)
    try:
        # Convert to float first to handle strings like "41587.0"
        serial = float(value)
        # Excel base date
        dt = pd.Timestamp('1899-12-30') + pd.Timedelta(days=serial)
        # Return as STRING YYYY-MM-DD (Looker loves this)
        return dt.strftime('%Y-%m-%d')
    except:
        # If it fails, try standard parsing
        try:
            dt = pd.to_datetime(value)
            return dt.strftime('%Y-%m-%d')
        except:
            return None

print("⏳ Cleaning dates...")
# We use a list comprehension which is often faster and avoids Pylance confusion
orders['Order Date'] = [clean_date_strict(x) for x in orders['Order Date']]
orders['Ship Date'] = [clean_date_strict(x) for x in orders['Ship Date']]

# 2. Merge Returns
# We join on Order ID. If a match is found, we flag it.
returns = returns.rename(columns={'Returned': 'Return_Status'})
# Some IDs in returns might be duplicates, so we drop duplicates in the returns table first
returns = returns.drop_duplicates(subset=['Order ID'])

merged_df = orders.merge(returns[['Order ID', 'Return_Status']], on='Order ID', how='left')
merged_df['Return_Status'] = merged_df['Return_Status'].fillna('Completed')

# 3. Merge People (Regional Managers)
# Join on Region
merged_df = merged_df.merge(people, on='Region', how='left')

# 4. Filter out Returned items for the Sales Analysis?
# Usually, for sales analysis, you want to see Gross Sales, but you might want a filter for Returns.
# We will keep all rows but now you have a 'Return_Status' column to filter by.

# Save to a new CSV
output_file = 'Master_Superstore.csv'
merged_df.to_csv(output_file, index=False)

print("-" * 30)
print(f"✅ DONE! Created file: {output_file}")
print("👀 PREVIEW of Order Date (First 5 rows):")
print(merged_df['Order Date'].head())
print("-" * 30)