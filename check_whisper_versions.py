#!/usr/bin/env python
"""Check faster-whisper version differences"""
import urllib.request
import json

def check_version_info(version):
    """Check PyPI for version info"""
    url = f"https://pypi.org/pypi/faster-whisper/{version}/json"
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read())
            info = data.get('info', {})

            print(f"\n{'='*60}")
            print(f"faster-whisper {version}")
            print(f"{'='*60}")
            print(f"Release Date: {data.get('releases', {}).get(version, [{}])[0].get('upload_time', 'Unknown')[:10]}")
            print(f"Summary: {info.get('summary', 'N/A')}")

            # Get dependencies
            requires = info.get('requires_dist', [])
            if requires:
                print(f"\nDependencies:")
                for req in requires:
                    if 'av' in req.lower():
                        print(f"  ⚠️  {req}")
                    else:
                        print(f"     {req}")

            return True
    except Exception as e:
        print(f"Error checking version {version}: {e}")
        return False

if __name__ == "__main__":
    print("Checking faster-whisper versions...")

    versions = ["0.10.0", "1.0.0", "1.0.1", "1.0.2", "1.0.3"]

    for version in versions:
        check_version_info(version)

    print("\n" + "="*60)
    print("Recommendation:")
    print("="*60)
