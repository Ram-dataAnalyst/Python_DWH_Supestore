r"""
Superstore standardization: standardize customer/product IDs and dates, replace geography and Order_ID, and preserve other source fields.

Input:
    D:\Ram\Superstore\*Orders*.csv

Output:
    D:\Ram\Superstore\synthetic_output\

Install:
    pip install pandas numpy
"""

from pathlib import Path
import re

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------

INPUT_DIR = Path(r"D:\Ram\Superstore\data\processing")
OUTPUT_DIR = INPUT_DIR / "synthetic_output"

RANDOM_SEED = 42
DATE_DAYFIRST = True  # True: ambiguous 03/04/2010 means 3 April 2010
# Explicitly process these six source files only.
SOURCE_FILES = [
    "Superstore_2009-12_Orders.csv",
    "Superstore_2011-14_Orders.csv",
    "Superstore_2012-15_Orders.csv",
    "Superstore_2015-18_Orders.csv",
    "Superstore_2019-22_Orders.csv",
    "Superstore_2023-26_Orders.csv",
]

GEOGRAPHY_MATCH_CHUNK_SIZE = 2000  # Lower if RAM is limited

rng = np.random.default_rng(RANDOM_SEED)


# ---------------------------------------------------------------------
# STANDARD SCHEMA AND RULES
# ---------------------------------------------------------------------

STANDARD_COLUMNS = [
    "Row_ID", "Order_ID", "Order_Date", "Ship_Date",
    "Ship_Mode", "Customer_ID", "Customer_Name",
    "Customer_Segment", "Country", "City", "State",
    "Postal_Code", "Region", "Product_ID", "Category",
    "Sub_Category", "Product_Name", "Sales", "Quantity",
    "Discount", "Profit", "Shipping_Cost",
    "Order_Priority", "Market",
]

GEOGRAPHY_COLUMNS = [
    "Country", "City", "State", "Postal_Code", "Market", "Region"
]

NUMERIC_COLUMNS = [
    "Sales", "Quantity", "Discount", "Profit", "Shipping_Cost"
]

DATE_COLUMNS = ["Order_Date", "Ship_Date"]

ALLOWED_REGIONS = [
    "Central", "East", "South", "West", "Caribbean",
    "Central Africa", "Central America", "Central Asia", "Central US",
    "Eastern Africa", "Eastern Asia", "Eastern Canada", "Eastern Europe",
    "Eastern US", "North Africa", "Northern Europe", "Oceania",
    "South America", "Southeastern Asia", "Southern Africa",
    "Southern Asia", "Southern Europe", "Southern US", "Western Africa",
    "Western Canada", "Western Europe", "Western US",
]


# Synthetic geography: 10 countries with 10 major-city/postal examples each.
# Postal codes are representative city-area examples, not exhaustive city ranges.
SYNTHETIC_GEOGRAPHY = {
    "United States": [
        ("New York", "New York", "10001", "US", "Eastern US"),
        ("Los Angeles", "California", "90012", "US", "Western US"),
        ("Chicago", "Illinois", "60601", "US", "Central US"),
        ("Houston", "Texas", "77002", "US", "Southern US"),
        ("Phoenix", "Arizona", "85004", "US", "Western US"),
        ("Philadelphia", "Pennsylvania", "19103", "US", "Eastern US"),
        ("San Antonio", "Texas", "78205", "US", "Southern US"),
        ("San Diego", "California", "92101", "US", "Western US"),
        ("Dallas", "Texas", "75201", "US", "Southern US"),
        ("San Jose", "California", "95113", "US", "Western US"),
    ],
    "Canada": [
        ("Toronto", "Ontario", "M5H 2N2", "Canada", "Eastern Canada"),
        ("Montreal", "Quebec", "H2Y 1C6", "Canada", "Eastern Canada"),
        ("Vancouver", "British Columbia", "V6B 1A1", "Canada", "Western Canada"),
        ("Calgary", "Alberta", "T2P 1J9", "Canada", "Western Canada"),
        ("Edmonton", "Alberta", "T5J 0N3", "Canada", "Western Canada"),
        ("Ottawa", "Ontario", "K1P 1J1", "Canada", "Eastern Canada"),
        ("Winnipeg", "Manitoba", "R3B 1B9", "Canada", "Eastern Canada"),
        ("Quebec City", "Quebec", "G1R 4P5", "Canada", "Eastern Canada"),
        ("Hamilton", "Ontario", "L8P 1A1", "Canada", "Eastern Canada"),
        ("Kitchener", "Ontario", "N2G 1A1", "Canada", "Eastern Canada"),
    ],
    "United Kingdom": [
        ("London", "England", "SW1A 1AA", "EU", "Western Europe"),
        ("Birmingham", "England", "B1 1AA", "EU", "Western Europe"),
        ("Manchester", "England", "M1 1AE", "EU", "Western Europe"),
        ("Glasgow", "Scotland", "G1 1AA", "EU", "Western Europe"),
        ("Leeds", "England", "LS1 1UR", "EU", "Western Europe"),
        ("Liverpool", "England", "L1 1JQ", "EU", "Western Europe"),
        ("Bristol", "England", "BS1 4ST", "EU", "Western Europe"),
        ("Sheffield", "England", "S1 2HE", "EU", "Western Europe"),
        ("Edinburgh", "Scotland", "EH1 1YZ", "EU", "Western Europe"),
        ("Leicester", "England", "LE1 5XY", "EU", "Western Europe"),
    ],
    "Germany": [
        ("Berlin", "Berlin", "10115", "EU", "Western Europe"),
        ("Hamburg", "Hamburg", "20095", "EU", "Western Europe"),
        ("Munich", "Bavaria", "80331", "EU", "Western Europe"),
        ("Cologne", "North Rhine-Westphalia", "50667", "EU", "Western Europe"),
        ("Frankfurt", "Hesse", "60311", "EU", "Western Europe"),
        ("Stuttgart", "Baden-Wurttemberg", "70173", "EU", "Western Europe"),
        ("Dusseldorf", "North Rhine-Westphalia", "40213", "EU", "Western Europe"),
        ("Leipzig", "Saxony", "04109", "EU", "Western Europe"),
        ("Dortmund", "North Rhine-Westphalia", "44135", "EU", "Western Europe"),
        ("Essen", "North Rhine-Westphalia", "45127", "EU", "Western Europe"),
    ],
    "France": [
        ("Paris", "Ile-de-France", "75001", "EU", "Western Europe"),
        ("Marseille", "Provence-Alpes-Cote d'Azur", "13001", "EU", "Western Europe"),
        ("Lyon", "Auvergne-Rhone-Alpes", "69001", "EU", "Western Europe"),
        ("Toulouse", "Occitanie", "31000", "EU", "Western Europe"),
        ("Nice", "Provence-Alpes-Cote d'Azur", "06000", "EU", "Western Europe"),
        ("Nantes", "Pays de la Loire", "44000", "EU", "Western Europe"),
        ("Strasbourg", "Grand Est", "67000", "EU", "Western Europe"),
        ("Montpellier", "Occitanie", "34000", "EU", "Western Europe"),
        ("Bordeaux", "Nouvelle-Aquitaine", "33000", "EU", "Western Europe"),
        ("Lille", "Hauts-de-France", "59000", "EU", "Western Europe"),
    ],
    "Australia": [
        ("Sydney", "New South Wales", "2000", "APAC", "Oceania"),
        ("Melbourne", "Victoria", "3000", "APAC", "Oceania"),
        ("Brisbane", "Queensland", "4000", "APAC", "Oceania"),
        ("Perth", "Western Australia", "6000", "APAC", "Oceania"),
        ("Adelaide", "South Australia", "5000", "APAC", "Oceania"),
        ("Gold Coast", "Queensland", "4217", "APAC", "Oceania"),
        ("Canberra", "Australian Capital Territory", "2600", "APAC", "Oceania"),
        ("Newcastle", "New South Wales", "2300", "APAC", "Oceania"),
        ("Wollongong", "New South Wales", "2500", "APAC", "Oceania"),
        ("Hobart", "Tasmania", "7000", "APAC", "Oceania"),
    ],
    "India": [
        ("Mumbai", "Maharashtra", "400001", "APAC", "Southern Asia"),
        ("Delhi", "Delhi", "110001", "APAC", "Southern Asia"),
        ("Bengaluru", "Karnataka", "560001", "APAC", "Southern Asia"),
        ("Hyderabad", "Telangana", "500001", "APAC", "Southern Asia"),
        ("Chennai", "Tamil Nadu", "600001", "APAC", "Southern Asia"),
        ("Kolkata", "West Bengal", "700001", "APAC", "Southern Asia"),
        ("Pune", "Maharashtra", "411001", "APAC", "Southern Asia"),
        ("Ahmedabad", "Gujarat", "380001", "APAC", "Southern Asia"),
        ("Jaipur", "Rajasthan", "302001", "APAC", "Southern Asia"),
        ("Lucknow", "Uttar Pradesh", "226001", "APAC", "Southern Asia"),
    ],
    "Japan": [
        ("Tokyo", "Tokyo", "100-0001", "APAC", "Eastern Asia"),
        ("Yokohama", "Kanagawa", "231-0005", "APAC", "Eastern Asia"),
        ("Osaka", "Osaka", "530-0001", "APAC", "Eastern Asia"),
        ("Nagoya", "Aichi", "450-0002", "APAC", "Eastern Asia"),
        ("Sapporo", "Hokkaido", "060-0001", "APAC", "Eastern Asia"),
        ("Fukuoka", "Fukuoka", "810-0001", "APAC", "Eastern Asia"),
        ("Kobe", "Hyogo", "650-0001", "APAC", "Eastern Asia"),
        ("Kyoto", "Kyoto", "600-8001", "APAC", "Eastern Asia"),
        ("Kawasaki", "Kanagawa", "210-0007", "APAC", "Eastern Asia"),
        ("Saitama", "Saitama", "330-0063", "APAC", "Eastern Asia"),
    ],
    "China": [
        ("Shanghai", "Shanghai", "200000", "APAC", "Eastern Asia"),
        ("Beijing", "Beijing", "100000", "APAC", "Eastern Asia"),
        ("Guangzhou", "Guangdong", "510000", "APAC", "Eastern Asia"),
        ("Shenzhen", "Guangdong", "518000", "APAC", "Eastern Asia"),
        ("Chengdu", "Sichuan", "610000", "APAC", "Eastern Asia"),
        ("Hangzhou", "Zhejiang", "310000", "APAC", "Eastern Asia"),
        ("Wuhan", "Hubei", "430000", "APAC", "Eastern Asia"),
        ("Nanjing", "Jiangsu", "210000", "APAC", "Eastern Asia"),
        ("Tianjin", "Tianjin", "300000", "APAC", "Eastern Asia"),
        ("Xian", "Shaanxi", "710000", "APAC", "Eastern Asia"),
    ],
    "Brazil": [
        ("Sao Paulo", "Sao Paulo", "01000-000", "LATAM", "South America"),
        ("Rio de Janeiro", "Rio de Janeiro", "20000-000", "LATAM", "South America"),
        ("Brasilia", "Federal District", "70000-000", "LATAM", "South America"),
        ("Salvador", "Bahia", "40000-000", "LATAM", "South America"),
        ("Fortaleza", "Ceara", "60000-000", "LATAM", "South America"),
        ("Belo Horizonte", "Minas Gerais", "30000-000", "LATAM", "South America"),
        ("Manaus", "Amazonas", "69000-000", "LATAM", "South America"),
        ("Curitiba", "Parana", "80000-000", "LATAM", "South America"),
        ("Recife", "Pernambuco", "50000-000", "LATAM", "South America"),
        ("Porto Alegre", "Rio Grande do Sul", "90000-000", "LATAM", "South America"),
    ],
}

COUNTRY_PREFIX = {
    "United States": "US", "Canada": "CA", "United Kingdom": "UK",
    "Germany": "GE", "France": "FR", "Australia": "AU",
    "India": "IN", "Japan": "JA", "China": "CH", "Brazil": "BR",
}

ALIASES = {
    "rowid": "Row_ID",
    "orderid": "Order_ID",
    "orderdate": "Order_Date",
    "shipdate": "Ship_Date",
    "shipmode": "Ship_Mode",
    "customerid": "Customer_ID",
    "customername": "Customer_Name",
    "customersegment": "Customer_Segment",
    "segment": "Customer_Segment",
    "country": "Country",
    "city": "City",
    "state": "State",
    "postalcode": "Postal_Code",
    "zipcode": "Postal_Code",
    "zip": "Postal_Code",
    "region": "Region",
    "productid": "Product_ID",
    "category": "Category",
    "productcategory": "Category",
    "subcategory": "Sub_Category",
    "productname": "Product_Name",
    "sales": "Sales",
    "quantity": "Quantity",
    "discount": "Discount",
    "profit": "Profit",
    "shippingcost": "Shipping_Cost",
    "orderpriority": "Order_Priority",
    "market": "Market",
    "province": "State",
    "countryregion": "Country",
    "stateprovince": "State",
    "orderquantity": "Quantity",
    "customer": "Customer_Name",
    "productsubcategory": "Sub_Category",
}

FALLBACK_VALUES = {
    "Ship_Mode": ["Standard Class", "Second Class", "First Class", "Same Day"],
    "Customer_Segment": ["Consumer", "Corporate", "Home Office"],
    "Category": ["Furniture", "Office Supplies", "Technology"],
    "Sub_Category": [
        "Accessories", "Appliances", "Art", "Binders", "Bookcases",
        "Chairs", "Copiers", "Envelopes", "Fasteners", "Furnishings",
        "Labels", "Machines", "Paper", "Phones", "Storage", "Supplies",
        "Tables"
    ],
    "Product_Name": [
        "Synthetic Standard Product A",
        "Synthetic Standard Product B",
        "Synthetic Standard Product C",
    ],
    "Order_Priority": ["Low", "Medium", "High", "Critical"],
}


# ---------------------------------------------------------------------
# GENERAL HELPERS
# ---------------------------------------------------------------------

def clean_column_key(value):
    return re.sub(r"[^a-z0-9]", "", str(value).strip().lower())


def clean_text_value(value):
    if pd.isna(value):
        return pd.NA
    value = str(value).strip()
    if not value or value.lower() in {"nan", "none", "null", "nat"}:
        return pd.NA
    return value


def normalize_customer_name(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().split()).casefold()


def read_csv_safely(path):
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(path, encoding=encoding, low_memory=False)
        except UnicodeDecodeError:
            continue
    raise UnicodeError(f"Could not decode: {path}")


def standardize_column_names(df):
    rename_map = {}
    for original in df.columns:
        key = clean_column_key(original)
        if key in ALIASES:
            rename_map[original] = ALIASES[key]
    df = df.rename(columns=rename_map)

    # Merge duplicate columns that map to the same standard name.
    if df.columns.duplicated().any():
        merged = pd.DataFrame(index=df.index)
        for col in dict.fromkeys(df.columns):
            same_name = df.loc[:, df.columns == col]
            merged[col] = same_name.bfill(axis=1).iloc[:, 0]
        df = merged

    for col in STANDARD_COLUMNS:
        if col not in df.columns:
            df[col] = pd.Series(pd.NA, index=df.index, dtype="object")

    return df[STANDARD_COLUMNS].copy()


def sample_pool(pool, size):
    if size <= 0 or not pool:
        return []
    indices = rng.integers(0, len(pool), size=size)
    return [pool[i] for i in indices]


def mode_first(series):
    values = series.dropna()
    if values.empty:
        return pd.NA
    counts = values.value_counts()
    winners = set(counts[counts == counts.max()].index)
    for value in values:
        if value in winners:
            return value
    return values.iloc[0]


# ---------------------------------------------------------------------
# DATE HANDLING
# ---------------------------------------------------------------------

def parse_one_date(value):
    if pd.isna(value):
        return pd.NaT
    try:
        return pd.to_datetime(
            str(value).strip(),
            errors="coerce",
            dayfirst=DATE_DAYFIRST
        )
    except (ValueError, TypeError, OverflowError):
        return pd.NaT


def parse_date_series(series):
    """
    Vectorized date parsing. This is much faster than calling a Python
    parsing function once per cell.
    """
    values = series.astype("string").str.strip()
    major_minor = tuple(int(part) for part in pd.__version__.split(".")[:2])

    if major_minor >= (2, 0):
        return pd.to_datetime(
            values, errors="coerce",
            dayfirst=DATE_DAYFIRST,
            format="mixed"
        )

    return pd.to_datetime(
        values, errors="coerce",
        dayfirst=DATE_DAYFIRST
    )


def standardize_dates(df, valid_order_date_pool):
    """
    Format dates as YYYY-MM-DD.
    Missing/invalid Order_Date is sampled from valid source order dates.
    Missing/invalid Ship_Date or Ship_Date <= Order_Date becomes
    Order_Date + exactly 2 days.
    """
    order_dates = parse_date_series(df["Order_Date"])
    ship_dates = parse_date_series(df["Ship_Date"])

    missing_order = order_dates.isna()
    if missing_order.any():
        if not valid_order_date_pool:
            raise ValueError("No valid source Order_Date exists to fill missing dates.")
        fills = sample_pool(valid_order_date_pool, int(missing_order.sum()))
        order_dates.loc[missing_order] = pd.to_datetime(fills)

    invalid_ship = ship_dates.isna() | (ship_dates <= order_dates)
    ship_dates.loc[invalid_ship] = (
        order_dates.loc[invalid_ship] + pd.Timedelta(days=2)
    )

    df["Order_Date"] = order_dates.dt.strftime("%Y-%m-%d")
    df["Ship_Date"] = ship_dates.dt.strftime("%Y-%m-%d")
    return df


# ---------------------------------------------------------------------
# SOURCE POOLS AND SYNTHETIC VALUE GENERATION
# ---------------------------------------------------------------------

def build_source_pools(raw_frames):
    pools = {col: [] for col in STANDARD_COLUMNS}
    for frame in raw_frames.values():
        for col in STANDARD_COLUMNS:
            values = frame[col].dropna().map(clean_text_value).dropna().tolist()
            pools[col].extend(values)
    return pools


def fill_missing_order_ids(df, source_name):
    missing = df["Order_ID"].isna()
    count = int(missing.sum())
    if count:
        prefix = re.sub(r"[^A-Za-z0-9]", "", Path(source_name).stem)[:18] or "SOURCE"
        df.loc[missing, "Order_ID"] = [
            f"SYN-{prefix}-{i:07d}" for i in range(1, count + 1)
        ]
    df["Order_ID"] = df["Order_ID"].astype("string").str.strip()
    return df


def fill_missing_customer_names(df, customer_name_pool):
    """Fill Customer_Name once per Order_ID so rows in an order stay together."""
    df["Customer_Name"] = df["Customer_Name"].map(clean_text_value).astype("object")
    known = df.dropna(subset=["Customer_Name"]).drop_duplicates("Order_ID")
    order_name_map = known.set_index("Order_ID")["Customer_Name"].to_dict()
    missing_orders = df.loc[df["Customer_Name"].isna(), "Order_ID"].drop_duplicates()
    unresolved = [x for x in missing_orders if x not in order_name_map]
    if unresolved:
        if customer_name_pool:
            order_name_map.update(dict(zip(
                unresolved, sample_pool(customer_name_pool, len(unresolved))
            )))
        else:
            order_name_map.update({
                order_id: f"Synthetic Customer {i:05d}"
                for i, order_id in enumerate(unresolved, start=1)
            })
    missing = df["Customer_Name"].isna()
    df.loc[missing, "Customer_Name"] = df.loc[missing, "Order_ID"].map(order_name_map)
    return df


def fill_general_columns(df, pools):
    excluded = {
        "Row_ID", "Order_ID", "Order_Date", "Ship_Date",
        "Customer_ID", "Customer_Name", *GEOGRAPHY_COLUMNS,
        # Product_ID and Product_Name are handled together after source fields
        # are standardized: Product_Name is retained, Product_ID is regenerated.
        "Product_ID", "Product_Name"
    }

    for col in STANDARD_COLUMNS:
        if col in excluded:
            continue

        if col in NUMERIC_COLUMNS:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            missing = df[col].isna()

            if missing.any():
                source_values = pd.to_numeric(
                    pd.Series(pools.get(col, [])), errors="coerce"
                ).dropna().tolist()

                if source_values:
                    fills = sample_pool(source_values, int(missing.sum()))
                else:
                    defaults = {
                        "Sales": (10.0, 500.0),
                        "Quantity": (1, 5),
                        "Discount": (0.0, 0.5),
                        "Profit": (-50.0, 100.0),
                        "Shipping_Cost": (1.0, 50.0),
                    }
                    low, high = defaults[col]
                    if col == "Quantity":
                        fills = rng.integers(
                            int(low), int(high) + 1, size=int(missing.sum())
                        )
                    else:
                        fills = rng.uniform(low, high, size=int(missing.sum()))

                df.loc[missing, col] = fills

            # Keep existing numeric precision; only coerce to numeric and fill blanks.
            # Do not round or otherwise alter supplied Sales, Profit, Discount, etc.
            df[col] = pd.to_numeric(df[col], errors="coerce")
            continue

        # Object dtype is intentional: IDs/text may be assigned to previously
        # empty columns without pandas float64 assignment errors.
        df[col] = df[col].astype("object").map(clean_text_value)
        missing = df[col].isna()
        if not missing.any():
            continue

        source_values = [
            clean_text_value(v)
            for v in pools.get(col, [])
            if not pd.isna(clean_text_value(v))
        ]

        if source_values:
            fills = sample_pool(source_values, int(missing.sum()))
        elif col in FALLBACK_VALUES:
            fills = sample_pool(FALLBACK_VALUES[col], int(missing.sum()))
        elif col == "Product_ID":
            fills = [f"SYN-PROD-{i:07d}" for i in range(1, int(missing.sum()) + 1)]
        else:
            fills = [
                f"Synthetic {col} {i:05d}"
                for i in range(1, int(missing.sum()) + 1)
            ]

        df.loc[missing, col] = np.asarray(fills, dtype=object)

    return df


# ---------------------------------------------------------------------
# CUSTOMER CONSISTENCY
# ---------------------------------------------------------------------

def enforce_one_customer_per_order(df):
    """Report conflicting source customer names per order without rewriting them."""
    key = "_Original_Order_ID"
    conflict_counts = df.groupby(key, sort=False)["Customer_Name"].nunique(dropna=True)
    conflict_keys = conflict_counts[conflict_counts > 1].index
    if len(conflict_keys):
        conflict_details = df[df[key].isin(conflict_keys)][
            [key, "Customer_Name", "Customer_ID"]
        ].copy()
        conflict_details.to_csv(OUTPUT_DIR / "Order_Customer_Conflicts.csv", index=False)
    else:
        conflict_details = pd.DataFrame(columns=[key, "Customer_Name", "Customer_ID"])
    return df, conflict_details


def assign_customer_ids(df):
    """
    Assign one sequential CUST-##### ID to each normalized Customer_Name.
    Existing Customer_ID values are intentionally replaced so the same
    customer name has exactly one standard ID across all six files.
    """
    normalized = (
        df["Customer_Name"].astype("string").str.strip()
        .str.replace(r"\s+", " ", regex=True).str.casefold()
    )
    if normalized.isna().any() or normalized.eq("").any():
        raise ValueError("Customer_Name must be populated before assigning Customer_ID.")

    unique_names = sorted(normalized.unique().tolist())
    name_to_id = {
        name: f"CUST-{i:05d}"
        for i, name in enumerate(unique_names, start=1)
    }
    df["Customer_ID"] = normalized.map(name_to_id).astype("string")

    mapping_frame = pd.DataFrame({
        "Normalized_Customer_Name": normalized,
        "Customer_Name": df["Customer_Name"].astype("string"),
        "Customer_ID": df["Customer_ID"],
    }).drop_duplicates().sort_values(
        ["Customer_ID", "Customer_Name"], kind="stable"
    )
    mapping_frame.to_csv(
        OUTPUT_DIR / "Customer_ID_Mapping_Report.csv",
        index=False, encoding="utf-8-sig"
    )
    print(
        f"Standardized {len(unique_names):,} unique customer names "
        "to sequential CUST-##### IDs."
    )
    return df


def resolve_customer_id_conflicts(df):
    """
    Resolve multiple Customer_ID values within the same original order.
    Select the most frequent nonblank ID in that order; if tied, retain the
    first ID encountered in source row order. Only conflicting orders change.
    A full audit of old IDs and the selected ID is written to disk.
    """
    key = "_Original_Order_ID"
    ids = df["Customer_ID"].astype("string").str.strip()
    conflict_counts = (
        df.assign(_check_customer_id=ids)
        .groupby(key, sort=False)["_check_customer_id"]
        .nunique(dropna=True)
    )
    conflict_keys = conflict_counts[conflict_counts > 1].index

    if len(conflict_keys) == 0:
        print("Customer_ID consistency: no conflicting original orders found.")
        return df

    work = pd.DataFrame({
        key: df[key].astype("string"),
        "Customer_ID": ids,
        "_row_position": np.arange(len(df)),
    })
    work = work[
        work[key].isin(conflict_keys)
        & work["Customer_ID"].notna()
        & work["Customer_ID"].ne("")
    ]

    ranked = (
        work.groupby([key, "Customer_ID"], sort=False)
        .agg(
            Occurrences=("Customer_ID", "size"),
            First_Row=("_row_position", "min"),
        )
        .reset_index()
        .sort_values(
            [key, "Occurrences", "First_Row"],
            ascending=[True, False, True],
            kind="stable",
        )
    )
    chosen = ranked.drop_duplicates(key).set_index(key)["Customer_ID"]

    audit = work.merge(
        ranked[[key, "Customer_ID", "Occurrences"]],
        on=[key, "Customer_ID"],
        how="left",
    )
    audit["Selected_Customer_ID"] = audit[key].map(chosen)
    audit["Was_Changed"] = audit["Customer_ID"].ne(audit["Selected_Customer_ID"])
    audit = audit.sort_values("_row_position", kind="stable")
    audit.to_csv(
        OUTPUT_DIR / "Customer_ID_Order_Conflict_Resolution.csv",
        index=False,
        encoding="utf-8-sig",
    )

    mask = df[key].isin(conflict_keys)
    df.loc[mask, "Customer_ID"] = df.loc[mask, key].map(chosen).to_numpy()
    df["Customer_ID"] = df["Customer_ID"].astype("string")

    changed_rows = int(audit["Was_Changed"].sum())
    print(
        f"Resolved Customer_ID conflicts in {len(conflict_keys):,} orders; "
        f"updated {changed_rows:,} rows. Audit: "
        "Customer_ID_Order_Conflict_Resolution.csv"
    )
    return df



def standardize_product_taxonomy(df):
    """
    Normalize known legacy sub-category labels to the corresponding standard
    taxonomy. Product_Name itself is never rewritten. Any remaining name-to-
    taxonomy ambiguity is written to an audit report.
    """
    legacy_subcategory_map = {
        "Binders and Binder Accessories": "Binders",
        "Pens & Art Supplies": "Art",
        "Storage & Organization": "Storage",
        "Rubber Bands": "Fasteners",
        "Scissors, Rulers and Trimmers": "Supplies",
        "Office Furnishings": "Furnishings",
        "Chairs & Chairmats": "Chairs",
        "Telephones and Communication": "Phones",
        "Computer Peripherals": "Accessories",
        "Office Machines": "Machines",
        "Copiers and Fax": "Copiers",
    }
    df["Category"] = df["Category"].astype("string").str.strip()
    df["Sub_Category"] = df["Sub_Category"].astype("string").str.strip()
    df["Sub_Category"] = df["Sub_Category"].replace(legacy_subcategory_map)

    # One product name should resolve to one category/sub-category pair.
    # Use the most frequent pair for a repeated name if the source taxonomy
    # conflicts; ties are resolved by first appearance. Record every changed row.
    key = (
        df["Product_Name"].astype("string").str.strip()
        .str.replace(r"\s+", " ", regex=True).str.casefold()
    )
    pairs = pd.DataFrame({
        "_product_key": key,
        "Category": df["Category"],
        "Sub_Category": df["Sub_Category"],
        "_row": np.arange(len(df)),
    })
    pairs = pairs.dropna(subset=["_product_key", "Category", "Sub_Category"])
    pair_counts = (
        pairs.groupby(
            ["_product_key", "Category", "Sub_Category"], sort=False
        ).agg(Occurrences=("_row", "size"), First_Row=("_row", "min"))
        .reset_index()
        .sort_values(
            ["_product_key", "Occurrences", "First_Row"],
            ascending=[True, False, True], kind="stable"
        )
    )
    selected = pair_counts.drop_duplicates("_product_key").set_index("_product_key")
    selected_map = selected[["Category", "Sub_Category"]]

    expected = pd.DataFrame({
        "Category": key.map(selected_map["Category"]),
        "Sub_Category": key.map(selected_map["Sub_Category"]),
    }, index=df.index)
    has_product_name = key.notna() & key.ne("")
    has_taxonomy = df["Category"].notna() & df["Sub_Category"].notna()
    mismatch = has_product_name & has_taxonomy & (
        df["Category"].ne(expected["Category"])
        | df["Sub_Category"].ne(expected["Sub_Category"])
    )
    if mismatch.any():
        audit = df.loc[mismatch, ["Product_Name", "Category", "Sub_Category"]].copy()
        audit["Selected_Category"] = expected.loc[mismatch, "Category"]
        audit["Selected_Sub_Category"] = expected.loc[mismatch, "Sub_Category"]
        audit.to_csv(
            OUTPUT_DIR / "Product_Taxonomy_Conflict_Resolution.csv",
            index=False, encoding="utf-8-sig"
        )
        df.loc[mismatch, "Category"] = expected.loc[mismatch, "Category"].to_numpy()
        df.loc[mismatch, "Sub_Category"] = expected.loc[mismatch, "Sub_Category"].to_numpy()
        print(
            f"Aligned category/sub-category for {int(mismatch.sum()):,} rows "
            "to the most common mapping for each product name. "
            "Audit: Product_Taxonomy_Conflict_Resolution.csv"
        )
    else:
        print("Product name/category/sub-category consistency: no conflicts.")
    return df


def assign_product_ids(df):
    """
    Assign one deterministic-format product ID per unique product name.
    ID = first two alphabetic characters of Category, a hyphen, first two
    alphabetic characters of Sub_Category, a hyphen, and a unique random
    six-digit number (example: OF-BI-012452). All rows for the same normalized
    Product_Name receive the same ID.
    """
    name_key = (
        df["Product_Name"].astype("string").str.strip()
        .str.replace(r"\s+", " ", regex=True).str.casefold()
    )
    if name_key.isna().any() or name_key.eq("").any():
        raise ValueError("Product_Name must be populated before assigning Product_ID.")

    def prefix_part(value):
        if pd.isna(value):
            value = ""
        letters = re.sub(r"[^A-Za-z]", "", str(value)).upper()
        return (letters[:2] if len(letters) >= 2 else (letters + "XX")[:2])

    product_info = pd.DataFrame({
        "_product_key": name_key,
        "Category": df["Category"].astype("string"),
        "Sub_Category": df["Sub_Category"].astype("string"),
        "_row": np.arange(len(df)),
    })
    counts = (
        product_info.groupby(
            ["_product_key", "Category", "Sub_Category"], sort=False
        ).agg(Occurrences=("_row", "size"), First_Row=("_row", "min"))
        .reset_index()
        .sort_values(
            ["_product_key", "Occurrences", "First_Row"],
            ascending=[True, False, True], kind="stable"
        )
    )
    product_info = counts.drop_duplicates("_product_key").copy()
    product_info["Prefix"] = (
        product_info["Category"].map(prefix_part)
        + product_info["Sub_Category"].map(prefix_part)
    )

    n = len(product_info)
    if n > 900000:
        raise ValueError("Too many unique product names for a six-digit product number.")
    random_numbers = rng.choice(
        np.arange(100000, 1000000, dtype=np.int64),
        size=n, replace=False
    )
    # Requested format: two-letter category + two-letter sub-category + number.
    # Keep the separators shown in the user's example: XX-YY-012345.
    product_info["Product_ID"] = (
        product_info["Prefix"].str[:2]
        + "-"
        + product_info["Prefix"].str[2:4]
        + "-"
        + np.char.zfill(random_numbers.astype(str), 6)
    )
    name_to_id = product_info.set_index("_product_key")["Product_ID"]
    df["Product_ID"] = name_key.map(name_to_id).astype("string")

    product_info[[
        "_product_key", "Category", "Sub_Category", "Prefix", "Product_ID"
    ]].rename(columns={"_product_key": "Normalized_Product_Name"}).to_csv(
        OUTPUT_DIR / "Product_ID_Mapping_Report.csv",
        index=False, encoding="utf-8-sig"
    )
    print(
        f"Assigned standardized IDs to {n:,} unique product names; "
        "all Product_ID values now follow XX-YY-######."
    )
    return df


# GEOGRAPHY CONSISTENCY
# ---------------------------------------------------------------------

def build_geography_reference():
    """Build a fixed catalogue of 10 countries and 10 city examples per country."""
    records = []
    for country, cities in SYNTHETIC_GEOGRAPHY.items():
        for city, state, postal_code, market, region in cities:
            records.append({
                "Country": country, "City": city, "State": state,
                "Postal_Code": postal_code, "Market": market, "Region": region,
            })
    geography = pd.DataFrame(records, columns=GEOGRAPHY_COLUMNS)
    if geography["Country"].nunique() != 10:
        raise ValueError("Geography catalogue must contain exactly 10 countries.")
    if geography.groupby("Country")["City"].nunique().min() < 10:
        raise ValueError("Each country must have at least 10 city entries.")
    if not geography["Region"].isin(ALLOWED_REGIONS).all():
        raise ValueError("Geography catalogue contains an unapproved Region.")
    return geography


def geography_conflict_report(df):
    """Report conflicting source geography before synthetic geography is assigned."""
    key = "_Original_Order_ID"
    counts = df.groupby(key, sort=False)[GEOGRAPHY_COLUMNS].nunique(dropna=False)
    conflict_keys = counts[(counts > 1).any(axis=1)].index
    if len(conflict_keys):
        report = df[df[key].isin(conflict_keys)][[key] + GEOGRAPHY_COLUMNS].copy()
        report.to_csv(OUTPUT_DIR / "Order_Geography_Conflicts.csv", index=False)
    else:
        report = pd.DataFrame(columns=[key] + GEOGRAPHY_COLUMNS)
    return report


def enforce_one_geography_per_order(df, geography_reference):
    """
    Assign one synthetic geography tuple per original Order_ID.
    Country assignment is balanced; all 10 city entries are represented per
    country when there are at least 10 orders per country. Source geography is
    intentionally replaced to produce the requested multi-country dataset.
    """
    conflict_details = geography_conflict_report(df)
    key = "_Original_Order_ID"
    order_table = df.drop_duplicates(key)[[key, "Order_Date"]].reset_index(drop=True)
    order_count = len(order_table)
    countries = list(SYNTHETIC_GEOGRAPHY)
    if order_count < 100:
        raise ValueError("At least 100 distinct orders are required for 10 countries x 10 cities.")

    shuffled_positions = rng.permutation(order_count)
    assigned_countries = np.empty(order_count, dtype=object)
    assigned_countries[shuffled_positions] = [countries[i % 10] for i in range(order_count)]
    order_table["Country"] = assigned_countries

    order_geo = order_table[[key, "Country"]].copy()
    for col in ["City", "State", "Postal_Code", "Market", "Region"]:
        order_geo[col] = ""

    # Only 10 country loops; the 100k order rows are handled as arrays.
    for country in countries:
        positions = np.flatnonzero(order_geo["Country"].to_numpy() == country)
        country_geo = geography_reference[geography_reference["Country"] == country].reset_index(drop=True)
        city_indices = np.arange(len(positions)) % len(country_geo)
        rng.shuffle(city_indices)
        selected = country_geo.iloc[city_indices]
        for col in ["City", "State", "Postal_Code", "Market", "Region"]:
            order_geo.loc[positions, col] = selected[col].to_numpy()

    order_geo = order_geo.set_index(key)
    for col in GEOGRAPHY_COLUMNS:
        df[col] = df[key].map(order_geo[col]).astype("string")
    return df, conflict_details


def generate_standardized_order_ids(df):
    """Create CC-YYYY-##### IDs; every row from one original order shares its ID."""
    key = "_Original_Order_ID"
    order_info = (
        df.drop_duplicates(key)[[key, "Country", "Order_Date", "Customer_ID"]]
        .copy().reset_index(drop=True)
    )
    years = pd.to_datetime(order_info["Order_Date"], errors="coerce").dt.year
    if years.isna().any():
        raise ValueError("Cannot create Order_ID: invalid Order_Date year exists.")
    order_info["Year"] = years.astype(int).astype(str)
    order_info["Country_Prefix"] = order_info["Country"].map(COUNTRY_PREFIX)
    if order_info["Country_Prefix"].isna().any():
        raise ValueError("Country prefix is missing for one or more orders.")

    generated = np.empty(len(order_info), dtype=object)
    for (prefix, year), group_indices in order_info.groupby(
        ["Country_Prefix", "Year"], sort=False
    ).groups.items():
        positions = np.asarray(list(group_indices), dtype=int)
        n = len(positions)
        if n > 90000:
            raise ValueError(f"{prefix}-{year} has over 90,000 orders; five-digit IDs cannot stay unique.")
        suffixes = rng.choice(np.arange(10000, 100000), size=n, replace=False)
        generated[positions] = [f"{prefix}-{year}-{x:05d}" for x in suffixes]

    order_info["Standardized_Order_ID"] = generated
    id_map = order_info.set_index(key)["Standardized_Order_ID"]
    df["Order_ID"] = df[key].map(id_map).astype("string")

    order_info[[key, "Standardized_Order_ID", "Country", "Year", "Customer_ID"]].rename(
        columns={key: "Original_Order_ID"}
    ).to_csv(OUTPUT_DIR / "Order_ID_Mapping_Report.csv", index=False)
    return df


# ---------------------------------------------------------------------
# VALIDATION AND REPORTS
# ---------------------------------------------------------------------

def validate_dataset(df, label):
    errors = []

    if list(df.columns) != STANDARD_COLUMNS:
        errors.append("Columns are missing, extra, or in the wrong order.")

    validation_columns = STANDARD_COLUMNS
    null_counts = df[validation_columns].isna().sum()
    null_columns = null_counts[null_counts > 0]
    if not null_columns.empty:
        errors.append(f"Null values remain: {null_columns.to_dict()}")

    invalid_regions = sorted(set(df["Region"].dropna()) - set(ALLOWED_REGIONS))
    if invalid_regions:
        errors.append(f"Unapproved Region values: {invalid_regions}")

    order_dates = pd.to_datetime(df["Order_Date"], errors="coerce")
    ship_dates = pd.to_datetime(df["Ship_Date"], errors="coerce")

    if order_dates.isna().any() or ship_dates.isna().any():
        errors.append("Invalid date values remain.")

    if not (ship_dates > order_dates).all():
        errors.append("Ship_Date is not later than Order_Date for every row.")

    if df["Product_ID"].isna().any():
        errors.append("Product_ID values remain missing.")
    if not df["Product_ID"].astype("string").str.match(r"^[A-Z]{2}-[A-Z]{2}-\d{6}$").all():
        errors.append("Product_ID values do not match the XX-YY-###### format.")

    if df["Row_ID"].duplicated().any():
        errors.append("Duplicate Row_ID values found.")

    if errors:
        raise ValueError(f"{label} validation failed:\n- " + "\n- ".join(errors))

    print(f"Validation passed: {label} ({len(df):,} rows)")


def write_reports(
    consolidated,
    source_summary,
    duplicate_count,
    customer_conflicts,
    geography_conflicts,
    geography_reference,
):
    generation = pd.DataFrame([
        ("Source files processed", len(source_summary)),
        ("Consolidated rows", len(consolidated)),
        ("Duplicate rows removed", duplicate_count),
        ("Unique customers", consolidated["Customer_ID"].nunique()),
        ("Unique orders", consolidated["Order_ID"].nunique()),
        ("Geography combinations in output",
         consolidated[GEOGRAPHY_COLUMNS].drop_duplicates().shape[0]),
        ("Rows in customer conflict report", len(customer_conflicts)),
        ("Rows in geography conflict report", len(geography_conflicts)),
    ], columns=["Metric", "Value"])
    generation.to_csv(
        OUTPUT_DIR / "Synthetic_Data_Generation_Report.csv", index=False
    )

    pd.DataFrame(source_summary).to_csv(
        OUTPUT_DIR / "Source_File_Summary.csv", index=False
    )

    pd.DataFrame([{
        "Duplicate_Rows_Removed": duplicate_count,
        "Rows_After_Deduplication": len(consolidated),
    }]).to_csv(OUTPUT_DIR / "Duplicate_Removal_Report.csv", index=False)

    geography_quality = (
        consolidated.groupby(GEOGRAPHY_COLUMNS, dropna=False)
        .size()
        .reset_index(name="Row_Count")
    )
    geography_quality.to_csv(
        OUTPUT_DIR / "Geography_Quality_Report.csv", index=False
    )

    geography_reference.to_csv(
        OUTPUT_DIR / "Geography_Combinations_Report.csv", index=False
    )

    country_city_report = (
        consolidated.groupby(GEOGRAPHY_COLUMNS)
        .size().reset_index(name="Order_Row_Count")
        .sort_values(["Country", "City"])
    )
    country_city_report.to_csv(
        OUTPUT_DIR / "Country_City_State_Postal_Report.csv", index=False
    )


# ---------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------

def main():
    if not INPUT_DIR.exists():
        raise FileNotFoundError(f"Input folder does not exist: {INPUT_DIR}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Resolve exactly the six configured source files.
    source_files = [INPUT_DIR / name for name in SOURCE_FILES]
    missing_files = [path.name for path in source_files if not path.is_file()]

    if missing_files:
        raise FileNotFoundError(
            "The following required source CSV files were not found in "
            f"{INPUT_DIR}:\\n- " + "\\n- ".join(missing_files)
        )

    print(f"Found all {len(source_files)} required source CSV files.")
    print("Loading original datasets...")
    raw_frames = {}
    source_summary = []

    for path in source_files:
        original = read_csv_safely(path)
        normalized = standardize_column_names(original)
        raw_frames[path.name] = normalized

        source_summary.append({
            "Source_File": path.name,
            "Original_Rows": len(original),
            "Original_Columns": len(original.columns),
        })
        print(f"Loaded: {path.name} | Rows: {len(original):,}")

    pools = build_source_pools(raw_frames)
    geography_reference = build_geography_reference()

    valid_order_date_pool = []
    for frame in raw_frames.values():
        valid_order_date_pool.extend(
            parse_date_series(frame["Order_Date"]).dropna().tolist()
        )

    if not valid_order_date_pool:
        raise ValueError(
            "No valid Order_Date values were found. At least one valid source "
            "Order_Date is needed to fill missing dates."
        )

    customer_name_pool = [
        clean_text_value(value)
        for value in pools["Customer_Name"]
        if not pd.isna(clean_text_value(value))
    ]

    print(f"\nComplete approved geography combinations: {len(geography_reference):,}")
    print("Starting standardization and synthetic value generation...")

    prepared_frames = []

    for filename, source_df in raw_frames.items():
        df = source_df.copy()

        # Normalize text fields. Keep raw date values until date parsing.
        for col in STANDARD_COLUMNS:
            if col not in DATE_COLUMNS and col != "Row_ID":
                df[col] = df[col].map(clean_text_value).astype("object")

        df = fill_missing_order_ids(df, filename)
        df = fill_missing_customer_names(df, customer_name_pool)
        df = fill_general_columns(df, pools)

        df["_Source_File"] = filename
        prepared_frames.append(df)
        print(f"Prepared: {filename} | Rows: {len(df):,}")

    combined = pd.concat(prepared_frames, ignore_index=True)

    # Preserve source IDs as grouping keys before replacing them.
    combined["_Original_Order_ID"] = combined["Order_ID"].astype("string").str.strip()

    # Standardize dates first because year is part of the replacement Order_ID.
    combined = standardize_dates(combined, valid_order_date_pool)

    # Keep one customer identity for all rows in each original order.
    combined = assign_customer_ids(combined)
    combined, customer_conflicts = enforce_one_customer_per_order(combined)

    # Standardize product taxonomy and assign one Product_ID per product name.
    combined = standardize_product_taxonomy(combined)
    combined = assign_product_ids(combined)

    # Replace source geography with a balanced synthetic 10-country geography.
    combined, geography_conflicts = enforce_one_geography_per_order(
        combined, geography_reference
    )

    # Replace numeric/mixed source Order_IDs with CC-YYYY-#####.
    combined = generate_standardized_order_ids(combined)

    # Deduplicate on the standardized business columns, excluding source file.
    before_dedup = len(combined)
    # Row_ID is regenerated, so it must not prevent otherwise identical
    # business records from being recognized as duplicates.
    dedup_columns = [col for col in STANDARD_COLUMNS if col != "Row_ID"]
    retained = combined.drop_duplicates(
        subset=dedup_columns, keep="first"
    ).copy()
    duplicate_count = before_dedup - len(retained)
    retained = retained.reset_index(drop=True)

    # Save individual standardized files. IDs are unique across these outputs.
    next_row_id = 1
    for filename in raw_frames:
        part = retained.loc[
            retained["_Source_File"] == filename, STANDARD_COLUMNS
        ].copy().reset_index(drop=True)

        part["Row_ID"] = range(next_row_id, next_row_id + len(part))
        next_row_id += len(part)

        output_file = OUTPUT_DIR / f"{Path(filename).stem}_Standardized.csv"
        part.to_csv(output_file, index=False, encoding="utf-8-sig")
        print(f"Saved: {output_file.name} | Rows: {len(part):,}")

    # Consolidated file: regenerate Row_ID after deduplication.
    consolidated = retained[STANDARD_COLUMNS].copy().reset_index(drop=True)
    consolidated["Row_ID"] = range(1, len(consolidated) + 1)
    consolidated = consolidated[STANDARD_COLUMNS]

    validate_dataset(consolidated, "Consolidated dataset")

    # Explicit order-level consistency checks.
    customer_per_order = consolidated.groupby("Order_ID")["Customer_ID"].nunique()
    customer_order_conflicts = customer_per_order[customer_per_order > 1]
    if len(customer_order_conflicts):
        print(
            f"WARNING: {len(customer_order_conflicts):,} generated orders contain "
            "multiple Customer_Name values in the source. Customer_ID remains "
            "consistent per Customer_Name; details are in Order_Customer_Conflicts.csv."
        )

    geography_per_order = consolidated.groupby("Order_ID")[GEOGRAPHY_COLUMNS].nunique()
    if (geography_per_order > 1).any().any():
        raise ValueError("An Order_ID has inconsistent geography.")

    if consolidated["Country"].nunique() < 10:
        raise ValueError("Final dataset has fewer than 10 countries.")
    city_counts = consolidated.groupby("Country")["City"].nunique()
    if (city_counts < 10).any():
        raise ValueError(f"Some countries have fewer than 10 cities: {city_counts.to_dict()}")
    id_ok = consolidated["Order_ID"].astype(str).str.match(r"^[A-Z]{2}-\d{4}-\d{5}$")
    if not id_ok.all():
        raise ValueError("One or more Order_ID values do not match CC-YYYY-#####.")

    consolidated_path = OUTPUT_DIR / "Superstore_Consolidated.csv"
    consolidated.to_csv(consolidated_path, index=False, encoding="utf-8-sig")

    write_reports(
        consolidated,
        source_summary,
        duplicate_count,
        customer_conflicts,
        geography_conflicts,
        geography_reference,
    )

    print("\n" + "=" * 65)
    print("STANDARDIZATION COMPLETED SUCCESSFULLY")
    print("=" * 65)
    print(f"Source files processed        : {len(source_files)}")
    print(f"Rows before duplicate removal : {before_dedup:,}")
    print(f"Duplicate rows removed        : {duplicate_count:,}")
    print(f"Consolidated rows             : {len(consolidated):,}")
    print(f"Unique customers              : {consolidated['Customer_ID'].nunique():,}")
    print(f"Unique orders                 : {consolidated['Order_ID'].nunique():,}")
    print(f"Countries                     : {consolidated['Country'].nunique():,}")
    print(f"Output folder                 : {OUTPUT_DIR}")
    print("=" * 65)


if __name__ == "__main__":
    main()
