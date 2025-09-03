from setuptools import setup, find_packages

setup(
    name="assistant_agi",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests",
        "numpy",
        "pandas",
        "strands-agents",
        "strands-agents-tools",
        "colorama",
        "halo",
        "rich",
        "jinja2",
        "caldav",
        "flask",
    ],
    extras_require={
        "dev": [
            "pytest",
            "pytest-cov",
            "black",
            "isort",
            "flake8",
        ],
        "api": [
            "flask",
            "gunicorn",  # For production deployment
        ],
    },
    author="Your Name",
    author_email="your.email@example.com",
    description="A Python package for an AI assistant with AGI capabilities",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/AssistantAGI",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    entry_points={
        'console_scripts': [
            'assistant-agi=assistant_agi.assistant:main',
            'assistant-agi-api=assistant_agi.api:run_server',
        ],
    },
)
