# Load with "source env.sh": Blood, and a single Xcode for compiling and linking.
export PATH="$HOME/.blood/bin:$PATH"
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
export SDKROOT=$(xcrun --sdk macosx --show-sdk-path)
