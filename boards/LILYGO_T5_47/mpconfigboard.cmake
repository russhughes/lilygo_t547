set(IDF_TARGET esp32)

set(BOARD_SDKCONFIG "${CMAKE_BINARY_DIR}/sdkconfig.lilygo")
file(WRITE "${BOARD_SDKCONFIG}"
    "CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y\n"
    "CONFIG_PARTITION_TABLE_CUSTOM=y\n"
    "CONFIG_PARTITION_TABLE_CUSTOM_FILENAME=\"${MICROPY_BOARD_DIR}/partitions.csv\"\n"
)

set(SDKCONFIG_DEFAULTS
    boards/sdkconfig.base
    boards/sdkconfig.spiram_esp32
    boards/sdkconfig.240mhz
    ${BOARD_SDKCONFIG}
)

set(MICROPY_FROZEN_MANIFEST "${MICROPY_BOARD_DIR}/manifest.py")
