# CloudFormation Analyzer

I was recently asked to provide a level of effort for converting over a thousand CloudFormation templates. Reviewing each one was going to be too time consuming and tedious so I decided to create a small Python script to attempt to score them for me. With a basic score I could attribute a number of hours to each of them to get a rough estimate.

## Usage

The script will recursively scan all `.yaml` and `.json` file extensions in the directory it is executed from. It will print a human readable breakdown and store a JSON file with the results for more programmability.

```bash
# clone the repo
git clone https://github.com/lallen-mission/cft-analyzer
cd cft-analyzer

# install the dependency
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# copy cloudformation templates to `templates`

# run the script
.venv/bin/python analyze.py
# results in results.json
```

Results:

```txt
[+] Recursively searching for CloudFormation templates.
 - Found CloudFormation string in `ec2.json`
 - Found CloudFormation string in `cur-aggregation.yaml`
 - Found CloudFormation string in `data-exports-aggregation.yaml`
 - Found CloudFormation string in `terraform-backend.yaml`

[+] Found 5 templates. Performing analysis.
 - `ec2.json` score: 16 (not complex)
 - `cur-aggregation.yaml` score: 58 (very complex)
 - `data-exports-aggregation.yaml` score: 166 (extremely complex)
 - `terraform-backend.yaml` score: 8 (not complex)
```