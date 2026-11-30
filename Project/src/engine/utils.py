# src/engine/utils.py
import random

def generate_proxies(count: int = 5):
    proxies = []
    for i in range(count):
        base = "https" if "https" in "http://" else "http://"
        proxy = f"{base}192.168.1.{i}:8080"
        proxies.append(proxy)
    return proxies

def get_user_agent_fingerprint():
    return {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    }