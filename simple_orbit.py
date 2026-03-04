import sys
from string import Template

import httpx
import numpy as np
import orekit
from loguru import logger
from orekit.pyhelpers import download_orekit_data_curdir, setup_orekit_curdir
from org.orekit.frames import FramesFactory
from org.orekit.orbits import KeplerianOrbit, OrbitType, PositionAngleType
from org.orekit.time import AbsoluteDate, TimeScalesFactory
from org.orekit.utils import Constants


def setup_logging() -> tuple[int, int]:
    logger.remove()
    logger_stderr = logger.add(
        sys.stderr,
        format=(
            "[<red>{time:YYYY-MM-DDTHH:mm:ss.SSSSSS!UTC}</red>]\t"
            "<yellow>{level}</yellow>\t"
            "<cyan>{message}</cyan>\t"
        ),
    )
    logger_filename = "orekit_sim.log"
    logger_file = logger.add(
        logger_filename,
        format=(
            "[<red>{time}</red>]\t"
            "<yellow>{level}</yellow>\t"
            "<cyan>{message}</cyan>\t"
        ),
        rotation="100 KB",
    )

    return (logger_stderr, logger_file)


elevation_data_base_url = Template(
    "https://api.opentopodata.org/v1/${dataset}?locations=${lat},${lon}"
)
default_map_dataset = "aster30m"

setup_logging()

logger.info("Begin simulation setup")

vm = orekit.initVM()
logger.info("Java VM initialised")
logger.info(f"Java version: {vm.java_version}")
logger.info(f"Orekit library version: {orekit.VERSION}")

# download_orekit_data_curdir()
# logger.info("Orekit data downloaded")

setup_orekit_curdir()
logger.info("Orekit data setup")

# Scenario timeframe
utc = TimeScalesFactory.getUTC()
start_date = AbsoluteDate(2026, 3, 3, 0, 0, 0.0, utc)
stop_date = AbsoluteDate(2026, 6, 3, 0, 0, 0.0, utc)

logger.debug(f"{stop_date.offsetFrom(start_date, utc)}")

# Orbit definition - using Keplerian elements for now
sma = 24464560.0
ecc = 0.0
inc = 0.122138
raan = 1.00681
anomaly = 0.048363
arg_perigee = 3.10686

circular_orbit = OrbitType.CIRCULAR.convertType(
    KeplerianOrbit(
        sma,
        ecc,
        inc,
        arg_perigee,
        raan,
        anomaly,
        PositionAngleType.MEAN,
        FramesFactory.getICRF(),
        start_date,
        Constants.WGS84_EARTH_MU,
    )
)

logger.debug(f"{circular_orbit=}")

# Point of interest coordinates
latitude = 67.878
longitude = 21.063

opentopodata = httpx.get(
    elevation_data_base_url.safe_substitute(
        dataset=default_map_dataset, lat=latitude, lon=longitude
    )
)
altitude = opentopodata.json()["results"][0]["elevation"]

logger.debug(f"{altitude=}")
