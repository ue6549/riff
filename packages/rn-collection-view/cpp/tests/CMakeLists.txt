cmake_minimum_required(VERSION 3.14)
project(RNCVTests CXX)

set(CMAKE_CXX_STANDARD 17)

# Suppress the timestamp warning you saw
if(POLICY CMP0135)
  cmake_policy(SET CMP0135 NEW)
endif()

# 1. Fetch Google Test (Using a stable, valid release URL)
include(FetchContent)
FetchContent_Declare(
  googletest
  URL https://github.com/google/googletest/archive/refs/tags/v1.14.0.zip
)
FetchContent_MakeAvailable(googletest)

# 2. Source files under test
set(RNCV_SRC
  ${CMAKE_CURRENT_SOURCE_DIR}/../LayoutCache.cpp
  ${CMAKE_CURRENT_SOURCE_DIR}/../SpatialIndex.cpp
  ${CMAKE_CURRENT_SOURCE_DIR}/../ScrollAlignment.cpp
  ${CMAKE_CURRENT_SOURCE_DIR}/../layouts/ListLayout.cpp
  ${CMAKE_CURRENT_SOURCE_DIR}/../layouts/GridLayout.cpp
)

# 3. Test executable
add_executable(rncv_tests
  ListLayoutTest.cpp
  ListLayoutIntegrationTest.cpp
  MVCCorrectionTest.cpp
  GridLayoutTest.cpp
  ${RNCV_SRC}
)

# 4. Include paths
target_include_directories(rncv_tests PRIVATE
  ${CMAKE_CURRENT_SOURCE_DIR}/..
  ${CMAKE_CURRENT_SOURCE_DIR}/stubs
)

# 5. Suppress RNCV logs in tests
target_compile_definitions(rncv_tests PRIVATE
  RNCV_ENABLE_NATIVE_LOGS=0
  RNCV_ENABLE_MVC_TRACE=0
)

# 6. Link GTest
target_link_libraries(rncv_tests gtest_main)