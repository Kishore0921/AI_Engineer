# Prerequisites & Setup
# pip install requests
import importlib.util
import json
import os
import sys


def verify_files(files: list[str]) -> list[str]:
    return [f for f in files if not os.path.exists(f)]


def verify_dependencies(packages: list[str]) -> list[str]:
    return [pkg for pkg in packages if importlib.util.find_spec(pkg) is None]


def verify_env_vars(required_vars: list[str]) -> list[str]:
    return [var for var in required_vars if not os.getenv(var)]


def verify_app_config(config_path: str, required_keys: list[str]) -> list[str]:
    issues = []
    if not os.path.exists(config_path):
        return [f"Missing config file: {config_path}"]

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        return [f"Invalid JSON syntax in {config_path}: {e.msg}"]

    for key in required_keys:
        if key not in config or config[key] in (None, ""):
            issues.append(f"Missing or empty config key: '{key}'")

    if config.get("debug") is True:
        issues.append("Unsafe setting: 'debug' must be false in production.")

    return issues


def run_deployment_check():
    # Define deployment requirements
    required_files = ["requirements.txt", "Dockerfile", "config.json"]
    required_packages = ["json", "logging", "requests"]
    required_env_vars = ["APP_ENV", "SECRET_KEY"]
    required_config_keys = ["app_name", "version", "debug"]

    missing_files = verify_files(required_files)
    missing_pkgs = verify_dependencies(required_packages)
    missing_envs = verify_env_vars(required_env_vars)
    config_issues = verify_app_config("config.json", required_config_keys)

    all_issues = (
        [f"Missing file: {f}" for f in missing_files]
        + [f"Missing package: {p}" for p in missing_pkgs]
        + [f"Missing env var: {e}" for e in missing_envs]
        + config_issues
    )

    print("=" * 50)
    print("DEPLOYMENT READINESS REPORT")
    print("=" * 50)

    if not all_issues:
        print("STATUS: [READY FOR DEPLOYMENT] All checks passed.")
        print("=" * 50)
        sys.exit(0)
    else:
        print(f"STATUS: [NOT READY] {len(all_issues)} requirement(s) failed:\n")
        for issue in all_issues:
            print(f"  - [FAIL] {issue}")
        print("\n" + "=" * 50)
        sys.exit(1)


if __name__ == "__main__":
    run_deployment_check()
