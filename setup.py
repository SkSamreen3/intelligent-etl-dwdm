"""
Setup script for Intelligent ETL Automation System
"""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='intelligent-etl',
    version='1.0.0',
    author='Data Warehousing & Data Mining Team',
    author_email='team@example.com',
    description='Intelligent ETL Automation System for Data Warehouse Using Machine Learning',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/example/intelligent-etl',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Libraries :: Python Modules',
        'Topic :: Database',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
    python_requires='>=3.8',
    install_requires=[
        'pandas>=1.3.0',
        'numpy>=1.21.0',
        'scikit-learn>=1.0.0',
        'scipy>=1.7.0',
        'PyYAML>=5.4.0',
        'SQLAlchemy>=1.4.0',
        'openpyxl>=3.6.0',
    ],
    extras_require={
        'dev': [
            'pytest>=6.2.0',
            'pytest-cov>=2.12.0',
            'black>=21.0',
            'flake8>=3.9.0',
            'mypy>=0.910',
        ],
        'viz': [
            'matplotlib>=3.4.0',
            'seaborn>=0.11.0',
            'plotly>=5.0.0',
        ],
        'docs': [
            'sphinx>=4.0.0',
            'sphinx-rtd-theme>=1.0.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'intelligent-etl=main:main',
        ],
    },
)
