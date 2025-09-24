import pandas as pd
import scipy.stats as stats

file_path = 'C:/Users/nogol/OneDrive - Ostravská univerzita/Dokumenty/QL/L2_all/vysledky/'
dataframes = {
    'A1_S': pd.read_csv(file_path + 'SUD_slovanske_A1/00_overall_output.txt', sep="\t"),
    'A1_N': pd.read_csv(file_path + 'SUD_neslovanske_A1/00_overall_output.txt', sep="\t"),
    'A1': pd.read_csv(file_path + 'SUD_A1/00_overall_output.txt', sep="\t"),
    'A2_S': pd.read_csv(file_path + 'SUD_slovanske_A2/00_overall_output.txt', sep="\t"),
    'A2_N': pd.read_csv(file_path + 'SUD_neslovanske_A2/00_overall_output.txt', sep="\t"),
    'A2': pd.read_csv(file_path + 'SUD_A2/00_overall_output.txt', sep="\t"),
    'B1_S': pd.read_csv(file_path + 'SUD_slovanske_B1/00_overall_output.txt', sep="\t"),
    'B1_N': pd.read_csv(file_path + 'SUD_neslovanske_B1/00_overall_output.txt', sep="\t"),
    'B1': pd.read_csv(file_path + 'SUD_B1/00_overall_output.txt', sep="\t"),
    'B2_S': pd.read_csv(file_path + 'SUD_slovanske_B2/00_overall_output.txt', sep="\t"),
    'B2_N': pd.read_csv(file_path + 'SUD_neslovanske_B2/00_overall_output.txt', sep="\t"),
    'B2': pd.read_csv(file_path + 'SUD_B2/00_overall_output.txt', sep="\t"),
    'C1_S': pd.read_csv(file_path + 'SUD_slovanske_C1/00_overall_output.txt', sep="\t"),
    'C1_N': pd.read_csv(file_path + 'SUD_neslovanske_C1/00_overall_output.txt', sep="\t"),
    'C1': pd.read_csv(file_path + 'SUD_C1/00_overall_output.txt', sep="\t"),
    'REF_CZ': pd.read_csv(file_path + 'REF_CZ/00_overall_output.txt', sep="\t")
}


class Table:
    def __init__(self, df):
        self.sentence_n = df.get('sentence_n', []).tolist()
        self.clause_n = df.get('clause_n', []).tolist()
        self.lds_n = df.get('lds_n', []).tolist()
        self.word_n = df.get('word_n', []).tolist()
        self.ASL_w = df.get('ASL_words', []).tolist()
        self.ASL_c = df.get('ASL_C', []).tolist()
        self.ACL_w = df.get('ACL_words', []).tolist()
        self.ACL_LDS = df.get('ACL_LDS', []).tolist()
        self.ALDSL = df.get('ALDSL', []).tolist()
        self.MDD = df.get('MDD', []).tolist()
        self.LexD = df.get('LexD', []).tolist()
        self.MATTR = df.get('MATTR', []).tolist()
        self.MHD = df.get('MHD', []).tolist()


# Create Table instances for each DataFrame
tables = {key: Table(df) for key, df in dataframes.items()}


# Normality check function
def is_normal(data, alpha=0.05):
    if len(data) < 3:  # Shapiro-Wilk test requires at least 3 data points
        return False
    stat, p = stats.shapiro(data)
    return p > alpha


# Function to perform statistical tests
def perform_tests(table1, table2, cols):
    results = {}
    for col in cols:
        data1 = getattr(table1, col)
        data2 = getattr(table2, col)
        if len(data1) == 0 or len(data2) == 0:  # Skip empty data
            results[col] = {'test': 'N/A', 'p-value': 'N/A'}
            continue
        if is_normal(data1) and is_normal(data2):
            stat, p = stats.ttest_ind(data1, data2)
            test = 't-test'
        else:
            stat, p = stats.mannwhitneyu(data1, data2)
            test = 'Mann-Whitney'
        results[col] = {'test': test, 'p-value': p}
    return results


# Columns to compare
columns = ['ASL_w', 'ASL_c', 'ACL_w', 'ACL_LDS', 'ALDSL', 'MDD', 'LexD', 'MATTR', 'MHD']

# Comparisons to perform
comparisons = [
    ('A1', ['A2', 'B1', 'B2', 'C1', 'REF_CZ']),
    ('A2', ['B1', 'B2', 'C1', 'REF_CZ']),
    ('B1', ['B2', 'C1', 'REF_CZ']),
    ('B2', ['C1', 'REF_CZ']),
    ('C1', ['REF_CZ']),
    ('A1_S', ['A1_N']),
    ('A2_S', ['A2_N']),
    ('B1_S', ['B1_N']),
    ('B2_S', ['B2_N']),
    ('C1_S', ['C1_N'])
]

# Perform tests and collect results
all_results = {}

for base, to_compare in comparisons:
    for comp in to_compare:
        key = f"{base} vs {comp}"
        all_results[key] = perform_tests(tables[base], tables[comp], columns)

# Display results
'''for comparison, results in all_results.items():
    print(f"Comparison: {comparison}")
    for col, result in results.items():
        print(f"  {col}: {result['test']} p-value = {result['p-value']}")
    print()'''

indices = ['ASL_w', 'ASL_c', 'ACL_w', 'ACL_LDS', 'ALDSL', 'MDD', 'LexD', 'MATTR', 'MHD']

# Prepare a dictionary to hold the data for each index
index_results = {index: {} for index in indices}

# Fill index_results with p-values and test names
for comparison, results in all_results.items():
    for index in indices:
        if comparison not in index_results[index]:
            index_results[index][comparison] = {}
        index_results[index][comparison]['p-value'] = results[index]['p-value']
        index_results[index][comparison]['test'] = results[index]['test']

# Create DataFrames for each index
dataframes = {}
for index, data in index_results.items():
    comparisons = list(data.keys())
    p_values = [data[comp]['p-value'] for comp in comparisons]
    tests = [data[comp]['test'] for comp in comparisons]
    df = pd.DataFrame({
        'Comparison': comparisons,
        f'{index}_p-value': p_values,
        f'{index}_test': tests
    })
    dataframes[index] = df

# Display the tables
for index, df in dataframes.items():
    print(f"Table for {index}")
    print(df)
    print()

for index, df in dataframes.items():
    df.to_csv(f'C:/Users/nogol/OneDrive - Ostravská univerzita/Dokumenty/QL/L2_all/vysledky/stat_testy/{index}_results.csv', index=False)
