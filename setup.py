from setuptools import setup, find_packages

setup(
    name="miniAI",
    version="5.0",
    description="miniAI 5.0 - A decoder-only transformer with Chain-of-Thought reasoning",
    author="miniAI Team",
    python_requires=">=3.9",
    install_requires=[
        "torch>=2.0.0",
        "flask>=2.3.0",
        "flask-cors>=4.0.0",
        "numpy>=1.24.0",
        "googlesearch-python>=1.2.3",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
        "pywebview>=3.6",
    ],
    entry_points={
        "console_scripts": [
            "miniAI=main:main",
        ],
    },
    include_package_data=True,
)
