#!/usr/bin/env python
"""Test which Azure OpenAI deployment works."""

from src.config import Config
from langchain_openai import AzureChatOpenAI

deployments = [
    "gpt-35-turbo",
    "gpt-35-turbo-16k",
    "gpt-4",
    "gpt-4-32k",
    "gpt-4-turbo",
    "gpt-4o",
    "gpt-4o-mini",
]

print(f"Testing endpoint: {Config.AZURE_OPENAI_ENDPOINT}")
print(f"API Version: {Config.AZURE_OPENAI_API_VERSION}")
print("-" * 60)

for deployment in deployments:
    try:
        print(f"\n🔄 Testing '{deployment}'...", end=" ")
        llm = AzureChatOpenAI(
            azure_deployment=deployment,
            openai_api_version=Config.AZURE_OPENAI_API_VERSION,
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
            api_key=Config.AZURE_OPENAI_API_KEY,
            temperature=0.1,
            max_retries=1,
        )
        
        # Make a test call
        response = llm.invoke([{"role": "user", "content": "Say 'OK' only"}])
        print(f"✅ WORKS! Response: {response.content[:50]}")
        
    except Exception as e:
        error_str = str(e)
        if "404" in error_str or "DeploymentNotFound" in error_str:
            print(f"❌ Not found (404)")
        elif "401" in error_str or "Unauthorized" in error_str:
            print(f"❌ Unauthorized (401)")
        else:
            print(f"❌ Error: {error_str[:80]}")

print("\n" + "-" * 60)
print("Done testing deployments")
