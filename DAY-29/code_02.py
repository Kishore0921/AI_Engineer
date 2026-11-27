#Prerequisites & Setup
#pip install openai requests
#export OPENAI_API_KEY="your-api-key-here"
import importlib.util
import os
import requests


def check_files(required_files: list[str]) -> list[tuple[str, bool]]:
    return [(f, os.path.exists(f)) for f in required_files]


def check_dependencies(packages: list[str]) -> list[tuple[str, bool]]:
    return [
        (pkg, importlib.util.find_spec(pkg) is not None) for pkg in packages
    ]


def check_env_vars(required_vars: list[str]) -> list[tuple[str, str]]:
    results = []
    for var in required_vars:
        val = os.getenv(var)
        if val:
            # Mask secret while confirming it is non-empty
            status = f"SET (Length: {len(val)} chars)"
        else:
            status = "MISSING"
        results.append((var, status))
    return results


def check_api_endpoints(endpoints: dict[str, str]) -> list[tuple[str, str]]:
    results = []
    for name, url in endpoints.items():
        try:
            response = requests.get(url, timeout=5)
            # Any HTTP response below 500 proves network & service reachability
            status = (
                f"ONLINE (HTTP {response.status_code})"
                if response.status_code < 500
                else f"ERROR (HTTP {response.status_code})"
            )
        except requests.RequestException as e:
            status = f"UNREACHABLE ({type(e).__name__})"
        results.append((name, status))
    return results


def generate_health_report():
    print("=" * 50)
    print("PROJECT READINESS & HEALTH REPORT")
    print("=" * 50)

    # 1. File Check
    print("\n[1] Core Project Files:")
    for fname, exists in check_files(["requirements.txt", ".env", "README.md"]):
        print(f"  {'[PASS]' if exists else '[WARN]'} {fname}")

    # 2. Dependency Check
    print("\n[2] Python Dependencies:")
    for pkg, installed in check_dependencies(["openai", "requests", "pydantic"]):
        print(f"  {'[PASS]' if installed else '[FAIL]'} {pkg}")

    # 3. Environment Variables (No secrets printed)
    print("\n[3] Environment Variables:")
    for var, status in check_env_vars(["OPENAI_API_KEY", "DATABASE_URL"]):
        tag = "[PASS]" if "SET" in status else "[FAIL]"
        print(f"  {tag} {var}: {status}")

    # 4. External API Connectivity
    print("\n[4] External API Connectivity:")
    endpoints = {
        "OpenAI API": "https://openai.com",
        "GitHub API": "https://github.com",
    }
    for name, status in check_api_endpoints(endpoints):
        tag = "[PASS]" if "ONLINE" in status else "[FAIL]"
        print(f"  {tag} {name}: {status}")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    generate_health_report()
