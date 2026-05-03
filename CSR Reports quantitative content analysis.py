import re
from pathlib import Path
from collections import defaultdict
import PyPDF2

# Paths

REPORT_FOLDER = Path(
    r"PathA"
)

OUTPUT_MATRIX_DIR = Path(
    r"PathB"
)

OUTPUT_COMPANY_FILE = OUTPUT_MATRIX_DIR / "MatrixA.csv"
OUTPUT_YEAR_FILE = OUTPUT_MATRIX_DIR / "MatrixB.csv"
OUTPUT_COMPANY_YEAR_FILE = OUTPUT_MATRIX_DIR / "MatrixC.csv"

# Configuration

OUTPUT_MATRIX_DIR.mkdir(parents=True, exist_ok=True)

# Auxiliary functions

def extract_text_from_pdf(pdf_path: Path) -> str:
    """
    Extracts the text from a PDF file and returns it as a string

    Reads all pages of the PDF, extracts the text from each page,
    and combines the text blocks with line breaks

    Args:
        pdf_path (Path): Path to PDF file

    Returns:
        str:Extracted Text from PDF file
    """ 
    text_chunks = []
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_chunks.append(page_text)
    return "\n".join(text_chunks)


def parse_company_and_year(pdf_path: Path):
    """
     Extracts the company name and fiscal year from the PDF filename in the format “Company YYYY.pdf”

    Args:
        pdf_path (Path): Path to PDF file

    Returns:
        tuple[str, str]: (company, year) with company and year as string

    """ 
    stem = pdf_path.stem  
    parts = stem.split(" ", 1)

    if len(parts) == 2:
        company = parts[0].strip()
        rest = parts[1]
        m = re.search(r"\d{4}", rest)
        if m:
            year = m.group(0)
        else:
            year = "unknown"
    else:
       
        company = stem
        year = "unkown"

    return company, year

# Defining categories and search terms

search_clusters = {
    "CSR-RUG": [
        "CSR-RUG",
        "CSR-Richtlinie-Umsetzungsgesetz",
        "German CSR Directive Implementation Act",
        "CSR Richtlinie Umsetzungsgesetz",
    ],
    "CSRD": [
        "CSRD",
        "2022/2464",
        "Corporate Sustainability Reporting Directive",
        "Richtlinie über die Nachhaltigkeitsberichterstattung von Unternehmen",
    ],
    "DIN EN ISO 14064-1": [
        "14064-1",
        "Spezifikation mit Anleitung zur quantitativen Bestimmung und Berichterstattung von Treibhausgasemissionen und Entzug von Treibhausgasen auf Organisationsebene",
        "Specification with guidance at the organization level for quantification and reporting of greenhouse gas emissions and removals",
        "14064 1",
    ],
    "ESRS": [
        "ESRS",
        "Europäische Standards für die Nachhaltigkeitsberichterstattung",
        "European Sustainability Reporting Standards",
        "2023/2772",
    ],
    "GHG Protocol Corporate Standard": [
        "GHG Protocol",
        "THG Protokoll",
        "GHG-Protocol",
        "Greenhouse Gas Protocol",
    ],
    "GHG Protocol Scope 2 Guidance": [
        "GHG Protocol Scope 2",
        "GHG-Protocol Scope 2",
        "Leitlinien für Scope-2-Emissionen",
        "Leitfaden der Greenhouse Gas Protocol Initiative zur Ermittlung von Scope-2-Emissionen"
    ],
    "GHG Protocol Scope 3 Guidance": [
        "GHG Protocol Technical Guidance for Calculating Scope 3 Emissions",
        "GHG Protocol Scope 3 Guidance",
        "THG Protokoll Scope 3 Leitfaden",
        "GHG Protocol Scope 3 Calculation Guidance",
    ],
    "GHG Protocol Scope 3 Standard": [
        "GHG Protocol Scope 3 Standard",
        "Corporate Value Chain (Scope 3)",
        "Corporate Value Chain Standard",
        "Scope-3-Standard",
    ],
    "GRI 1-3 Universal Standards": [
        "GRI 1",
        "GRI-Standards",
        "GRI Universelle Standards",
        "GRI Universal Standards",
    ],
    "GRI 305 Emissions": [
        "GRI 305",
        "305-",
        "305: Emission",
        "305 Emission",
    ],
    "IFRS S1 & S2": [
        "IFRS S1",
        "IFRS S2",
        "International Financial Reporting Standards Sustainability",
        "global accounting and sustainability disclosure standards",
    ],
    "NFRD": [
        "2014/95",
        "NFRD",
        "Richtlinie über die nichtfinanzielle Berichterstattung",
        "Non-Financial Reporting Directive",
    ],
    "NFRD: Supplement on reporting climate-related information": [
        "2019/C 209/01",
        "Leitlinien für die Berichterstatung über nichtfinanzielle Informationen: Nachtrag zur klimabezogenen Berichterstattung",
        "Guidelines on non-financial reporting: Supplement on reporting climate-related information",
        "NFRD Leitlinien klimabezogene Berichterstattung",
    ],
    "NFRD: Guidelines on non-financial reporting ": [
        "2017/C 215/01",
        "Leitlinien für die Berichterstattung über nichtfinanzielle Informationen (Methode zur Berichterstattung über nichtfinanzielle Informationen)",
        "Guidelines on non-financial reporting (methodology for reporting non-financial information)",
        "NFRD Leitlinien nichtfinanzielle Informationen",
    ],
    "Taxonomy Regulation": [
        "2020/852",
        "Taxonomie",
        "Taxonomy",
        "establishment of a framework to facilitate sustainable investment",
    ],
    "Taxonomy Regulation: Delegated Regulation Climate": [
        "2021/2139",
        "Taxonomy Climate Delegated Act",
        "festlegung der technischen Bewertungskriterien, anhand deren bestimmt wird, unter welchen Bedingungen davon auszugehen ist, dass eine Wirtschaftstätigkeit einen wesentlichen Beitrag zum Klimaschutz oder zur Anpassung an den Klimawandel leistet, und anhand deren bestimmt wird, ob diese Wirtschaftstätigkeit erhebliche Beeinträchtigungen eines der übrigen Umweltziele vermeidet",
        "establishing the technical screening criteria for determining the conditions under which an economic activity qualifies as contributing substantially to climate change mitigation or climate change adaptation and for determining whether that economic activity causes no significant harm to any of the other environmental objectives",
    ],
    "Taxonomy Regulation: Delegated Regulation Disclosure": [
        "2021/2178",
        "Taxonomy Disclosures Delegated Act",
        "Festlegung des Inhalts und der Darstellung der Informationen, die von Unternehmen, die unter Artikel 19a oder Artikel 29a der Richtlinie 2013/34/EU fallen, in Bezug auf ökologisch nachhaltige Wirtschaftstätigkeiten offenzulegen sind, und durch Festlegung der Methode, anhand deren die Einhaltung dieser Offenlegungspflicht zu gewährleisten ist",
        "specifying the content and presentation of information to be disclosed by undertakings subject to Articles 19a or 29a of Directive 2013/34/EU concerning environmentally sustainable economic activities, and specifying the methodology to comply with that disclosure obligation",
    ],
    "TCFD Guidance on Metrics, Targets, and Transition Plans": [
        "TCFD Guidance on Metrics Targets and Transition Plans",
        "Leitlinien der TCFD zu Kennzahlenzielen und Übergangspläne",
        "guidance on climate transition plans",
        "Leitlinien für Klimaübergangspläne",
    ],
    "TCFD Implementing the Recommendations":[
        "Implementing the TCFD Recommendations",
        "TCFD Implementation Guidance",
        "TCFD Tractical Guidance",
        "TCFD-Empfehlungen"
    ],
    "TCFD Recommendations on Climate-Related Financial Disclosures":[
        "TCFD",
        "Task Force on Climate-related Financial Disclosures",
        "Climate-related Financial Disclosures",
        "Arbeitsgruppe für klimabezogene Finanzberichterstattung",
    ]
}

laws = sorted(search_clusters.keys())

# Import text

report_files = sorted(REPORT_FOLDER.glob("*.pdf"))
if not report_files:
    raise FileNotFoundError(f"Im Ordner {REPORT_FOLDER} no PDF files found.")

print("found reports:")
for pdf in report_files:
    print("  -", pdf.name)

# Define matrices

company_law_counts = defaultdict(lambda: defaultdict(int))

year_law_counts = defaultdict(lambda: defaultdict(int))

company_year_law_counts = defaultdict(lambda: defaultdict(int))

def normalize_for_search(s: str) -> str:
    """
   Normalizes text
    - Lowercase only
    - Removes line breaks with hyphenation
    - Reduces any sequence of whitespace characters to a single space
    - Removes leading and trailing spaces

    Args:
        s (str): Input text

    Returns:
        str: Normalized text
    """

    s = s.lower()
    s = re.sub(r"-\s+", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()

prepared_search_clusters = {    law_name: [
        normalize_for_search(kw)
        for kw in keywords
        if kw.strip()
    ]
    for law_name, keywords in search_clusters.items()
}

# Search the reports

print("\nSearch all reports across all SearchClusters...\n")

for pdf_path in report_files:
    company, year = parse_company_and_year(pdf_path)
    company_year_key = f"{company} {year}"

    print(f"Report: {pdf_path.name}  ->  Company='{company}', Year='{year}'")

    text = extract_text_from_pdf(pdf_path)
    text_norm = normalize_for_search(text)

    for law_name, norm_keywords in prepared_search_clusters.items():
        found = False  

        for kw_norm in norm_keywords:
            if not kw_norm:
                continue

            if kw_norm in text_norm:
                found = True
                break  

        if found:
            company_law_counts[company][law_name] = 1
            year_law_counts[year][law_name] = 1
            company_year_law_counts[company_year_key][law_name] = 1

print("\nSearch completed.\n")

# Create matrices

def write_matrix_csv(output_path: Path, column_keys, data_dict, row_labels):
    """
    Writes a matrix as a CSV file using ; as the delimiter

    The first column contains the row labels (law names)
    The columns correspond to the entries in `column_keys` (company, reporting year)
    For each combination, a value is written from `data_dict[col].get(law_name, 0)`

    Args:
        output_path (Path): Path of CSV file
        column_keys (Iterable[str]): Column header
        data_dict (Mapping[str, Mapping[str, int]]):
            Nested dictionary: outer columns (Company, Fiscal Year), inner value (1 = found, 0 = not found)
        row_labels (Iterable[str]): Row labels

    Returns:
        None: CSV file is saved

    """
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("law;" + ";".join(column_keys) + "\n")

        for law_name in row_labels:
            row_values = []
            for col in column_keys:
                val = data_dict[col].get(law_name, 0)
                row_values.append(str(val))
            f.write(law_name + ";" + ";".join(row_values) + "\n")


companies = sorted(company_law_counts.keys())
write_matrix_csv(OUTPUT_COMPANY_FILE, companies, company_law_counts, laws)
print(f"Matrix Company x Laws saved as:\n  {OUTPUT_COMPANY_FILE}")

years = sorted(year_law_counts.keys())
write_matrix_csv(OUTPUT_YEAR_FILE, years, year_law_counts, laws)
print(f"Matrix for fiscal year x Laws saved as:\n  {OUTPUT_YEAR_FILE}")

company_year_keys = sorted(company_year_law_counts.keys())
write_matrix_csv(OUTPUT_COMPANY_YEAR_FILE, company_year_keys, company_year_law_counts, laws)
print(f"Matrix Company + Reporting Year x Laws saved as:\n  {OUTPUT_COMPANY_YEAR_FILE}")
