from setuptools import setup, find_packages

setup(
    name="clvr-mev-protection",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "web3>=6.0.0",
        "numpy>=1.24.0",
        "pandas>=2.0.0",
        "scipy>=1.10.0",
    ],
    author="Your Name",
    author_email="your.email@example.com",
    description="CLVR transaction ordering and MEV protection for AMMs",
    keywords="defi mev transaction-ordering clvr ethereum",
    python_requires=">=3.8",
)
