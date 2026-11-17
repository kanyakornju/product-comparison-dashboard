import pandas as pd
from scipy import stats
from pathlib import Path

# works with any computer but the file has to be in data folder
DATA_PATH = Path(__file__).parent/"data"/"Junior_Automation_Engineer_Exercise.xlsx"
DATA_SHEET = "Data"
PRODUCT_SHEET = "Product_Codes"

# columns the app needs
DESCRIPTORS = [
    "Sweet", "Bitter", "Creamy", "Smooth", "Melting", "Cocoa", "Milky",
    "Caramel", "Vanilla", "Nutty", "Fruity", "Floral", "Grainy", "Waxy",
]
ALL_COLUMNS = ["Respondent_ID", "Product", "Overall_Liking", "Purchase_Intent"] + DESCRIPTORS

# add top-box score
TOP_BOX_SCORES = {"Overall_Liking": [7, 8, 9], "Purchase_Intent": [4, 5]}
ALPHA = 0.05 # 95% confidence level

EMPTY_MSG = "No data for these filters. Please change the filters."
NEED_THREE_MSG = ("The superiority test needs 3 products. "
                  "Please select all products and widen the score filters."
)

PRODUCT_ORDER = []

def load_data(path = DATA_PATH):
    global PRODUCT_ORDER
    df = pd.read_excel(path, sheet_name = DATA_SHEET)
    product_df = pd.read_excel(path, sheet_name = PRODUCT_SHEET)

    # strip leading and trailing whitespace
    df.columns = df.columns.astype(str).str.strip()
    product_df.columns = product_df.columns.astype(str).str.strip()

    # handle missing columns
    missing = [col for col in ALL_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}. Columns Found: {list(df.columns)}")
    if not {"Product", "Product_Name"} <= set(product_df.columns):
        raise ValueError(f"{PRODUCT_SHEET} needs the columns Product and Product_Name.")
    # map product name with product code
    names = {str(code).strip(): name for code, name in zip(product_df["Product"], product_df["Product_Name"])} # create product names dict
    PRODUCT_ORDER = list(product_df["Product_Name"])
    df["Product"] = df["Product"].astype(str).str.strip().map(names) # replace value from dict
    
    if df["Product"].isna().any():
        raise ValueError("Some product codes in the Data sheet are not in the Product_Codes sheet")

    #remove duplicate of ID and Product
    return df.drop_duplicates(subset = ["Respondent_ID", "Product"])

def product_order(df):
    """To handle missing product filter by user"""
    present = set(df["Product"].unique())
    return [p for p in PRODUCT_ORDER if p in present]

def filter_data(df, products, liking, intent):
    """Keep rows for chosen data from users"""
    mask = (
        df["Product"].isin(list(products))
        & df["Overall_Liking"].between(*liking)
        & df["Purchase_Intent"].between(*intent)
    )
    return df[mask]

def mean_score(df, measure):
    """Card 1: mean of one measure for each product"""
    return df.groupby("Product")[measure].mean().reindex(product_order(df))

def top_box_pct(df):
    """Card 2: percentage of respondents in the top box for liking and intent"""
    result = {}
    for measure, top_box in TOP_BOX_SCORES.items():
        scores = df[["Product",measure]].dropna() #count only got score
        topbox_score = scores[measure].isin(top_box) #check whether score is in the top box 
        result[measure] = topbox_score.groupby(scores["Product"]).mean()*100 
    return pd.DataFrame(result).reindex(product_order(df))

def descriptor_pct(df):
    """Card 3: percentage of 1s for each descriptor and product"""
    pct = df.groupby("Product")[DESCRIPTORS].mean()*100 #0,1 and null
    return pct.T[product_order(df)]

def superiority_test(df, alpha=ALPHA):
    """Card 4: The product is "Superior" only if its mean Overall_Liking is significantly higher than BOTH of the other products."""
    if len(df) == 0:
        return {"message": EMPTY_MSG}
    #The best one need to compare with every product
    if df["Product"].nunique() < 3:
        return {"message": NEED_THREE_MSG}
    
    means = df.groupby("Product")["Overall_Liking"].mean()
    best = means.idxmax()
    wide = df.pivot(index = "Respondent_ID", columns = "Product",values = "Overall_Liking")
    others = [i for i in product_order(df) if i != best]

    tests = []
    for other in others:
        pair = wide[[best,other]].dropna() #only respondents with both scores
        if len(pair) < 2:
            return {"message": f"Not enough respondents scored both {best} and "
                               f"{other}. Please widen the filters."}
        
        result = stats.ttest_rel(pair[best], pair[other], alternative="greater")
        
        tests.append({"other": other, "p_value": result.pvalue, "pairs": len(pair)})
    #Superior only if EVERY test is significant
    is_superior = all(test["p_value"] < alpha for test in tests)        
    return {"best": best, "best_mean": means[best], "superior": is_superior, "results": tests}

