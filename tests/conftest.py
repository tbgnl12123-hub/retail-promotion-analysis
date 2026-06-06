import os
import sys
from pathlib import Path

import pytest


CONDA_JVM_PATH = Path(sys.prefix) / "lib" / "jvm"
if CONDA_JVM_PATH.exists():
    java_home = str(CONDA_JVM_PATH)
    java_bin = str(CONDA_JVM_PATH / "bin")
    os.environ["JAVA_HOME"] = java_home

    path_entries = os.environ.get("PATH", "").split(os.pathsep)
    path_entries = [entry for entry in path_entries if entry != java_bin]
    if java_bin not in path_entries:
        os.environ["PATH"] = os.pathsep.join([java_bin, *path_entries])

from pyspark.sql import SparkSession


@pytest.fixture(scope="session")
def spark():
    session = (
        SparkSession.builder.master("local[2]")
        .appName("retail-promotion-analysis-tests")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    yield session
    session.stop()
