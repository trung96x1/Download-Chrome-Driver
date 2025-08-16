# This script checks the current version of Google Chrome installed on the system,
# finds the matching ChromeDriver version, and downloads chromedriver.exe to the current folder.
import os
import re
import requests
import zipfile
import sys
import subprocess

def get_chromedriver_version(driver_path):
    """Return the version string of the given chromedriver.exe, or None if not found/invalid."""
    if not os.path.exists(driver_path):
        return None
    try:
        process = subprocess.run([driver_path, '--version'], capture_output=True, text=True)
        match = re.search(r'([\d.]+)', process.stdout)
        if match:
            return match.group(1)
    except Exception:
        pass
    return None

def get_chrome_version():
    # 1. For Windows, use reg query to get Chrome version
    try:
        process = subprocess.run([
            'reg', 'query', r'HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon', '/v', 'version'
        ], capture_output=True, text=True)
        match = re.search(r'version\s+REG_SZ\s+([\d.]+)', process.stdout)
        if match:
            return match.group(1)
    except Exception:
        pass

    # 2. Try PowerShell VersionInfo method
    chrome_paths = [
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'
    ]
    for path in chrome_paths:
        if os.path.exists(path):
            try:
                ps_cmd = f'(Get-Item "{path}").VersionInfo.ProductVersion'
                process = subprocess.run(['powershell', '-Command', ps_cmd], capture_output=True, text=True)
                version = process.stdout.strip()
                if re.match(r'^[\d.]+$', version):
                    return version
            except Exception:
                pass
    return None

def get_latest_chromedriver_version(chrome_version):
    # Use Chrome for Testing API to get the correct ChromeDriver version
    # See: https://googlechromelabs.github.io/chrome-for-testing/
    cft_url = 'https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json'
    resp = requests.get(cft_url)
    if resp.status_code == 200:
        data = resp.json()
        chrome_version = chrome_version.split(".")[0]  # Use major version
        # Try to find the closest match for the user's Chrome version
        for channel in data.get("channels", {}).values():
            version = channel.get("version", "")
            if version.startswith(chrome_version + "."):
                print(f"Found matching ChromeDriver version: {version}")
                return version
        # fallback: return stable version
        stable = data.get("channels", {}).get("Stable", {})
        if stable and "version" in stable:
            print(f"Fallback to stable ChromeDriver version: {stable['version']}")
            return stable["version"]
    return None

def download_and_extract_chromedriver(version, dest_folder):
    # Use Chrome for Testing API to get the download URL
    cft_url = 'https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json'
    resp = requests.get(cft_url)
    if resp.status_code != 200:
        print("Failed to fetch Chrome for Testing download info.")
        return
    data = resp.json()
    # Find the channel/version that matches
    download_url = None
    for channel in data.get("channels", {}).values():
        if channel.get("version", "") == version:
            downloads = channel.get("downloads", {})
            for item in downloads.get("chromedriver", []):
                if item.get("platform") == "win64":
                    download_url = item.get("url")
                    break
    if not download_url:
        print(f"Could not find download URL for ChromeDriver version {version} (win64).")
        return
    import tempfile
    zip_path = os.path.join(dest_folder, 'chromedriver_win64.zip')
    print(f"Downloading ChromeDriver {version} from Chrome for Testing API...")
    resp = requests.get(download_url, stream=True)
    if resp.status_code == 200:
        with open(zip_path, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        # Create temp folder
        temp_dir = tempfile.mkdtemp(dir=dest_folder)
        chromedriver_path = None
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            # Find chromedriver.exe in temp_dir
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    if file.lower() == 'chromedriver.exe':
                        chromedriver_path = os.path.join(root, file)
                        break
                if chromedriver_path:
                    break
            if chromedriver_path:
                dest_path = os.path.join(dest_folder, 'chromedriver.exe')
                shutil.copy2(chromedriver_path, dest_path)
                print("chromedriver.exe downloaded successfully.")
            else:
                print("chromedriver.exe not found in the archive.")
        finally:
            # Clean up temp folder and zip
            shutil.rmtree(temp_dir, ignore_errors=True)
            os.remove(zip_path)
    else:
        print(f"Failed to download chromedriver for version {version}.")

def main():
    chrome_version = get_chrome_version()
    if not chrome_version:
        print("Could not detect Google Chrome version.")
        sys.exit(1)
    print(f"Detected Chrome version: {chrome_version}")

    dest_folder = os.path.dirname(os.path.abspath(__file__))
    chromedriver_path = os.path.join(dest_folder, 'chromedriver.exe')
    current_driver_version = get_chromedriver_version(chromedriver_path)
    if current_driver_version:
        print(f"Current chromedriver.exe version: {current_driver_version}")
        # Compare major versions
        try:
            chrome_major = int(chrome_version.split('.')[0])
            driver_major = int(current_driver_version.split('.')[0])
            if driver_major >= chrome_major:
                print("Current chromedriver.exe is up to date.")
                return
            else:
                print("Current chromedriver.exe is outdated. Downloading new version...")
        except Exception:
            print("Could not compare versions, downloading new chromedriver.exe...")
    else:
        print("No chromedriver.exe found. Downloading...")

    driver_version = get_latest_chromedriver_version(chrome_version)
    if not driver_version:
        print("Could not find matching ChromeDriver version.")
        sys.exit(1)
    print(f"Matching ChromeDriver version: {driver_version}")

    download_and_extract_chromedriver(driver_version, dest_folder)

if __name__ == "__main__":
    main()