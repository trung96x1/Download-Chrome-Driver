# ChromeDriver Auto Downloader

This Python script automatically checks your installed Google Chrome version and downloads the matching `chromedriver.exe` to the script's folder. It only downloads a new driver if the current one is missing or outdated.

## Features
- Detects your installed Google Chrome version (Windows only)
- Checks if the correct `chromedriver.exe` is already present
- Downloads and extracts the correct version from the official Chrome for Testing API
- Keeps only `chromedriver.exe` in the script folder

## Requirements
- Python 3.6+
- Windows OS
- Google Chrome installed
- `requests` Python package

## Installation
1. Clone or download this repository.
2. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```

## Usage
Run the script:
```sh
python main.py
```
Build exe file :
```sh
pyinstaller --onefile --noconsole .\main.py
```

- The script will check your Chrome version and download the correct `chromedriver.exe` if needed.
- The driver will be placed in the same folder as the script.

## Notes
- Only the `requests` package is required.
- The script uses Windows registry and PowerShell to detect Chrome version.
- The script uses the official [Chrome for Testing](https://googlechromelabs.github.io/chrome-for-testing/) API for downloads.

## License
MIT
