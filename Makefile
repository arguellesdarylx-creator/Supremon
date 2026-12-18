TARGET := supremon
BUILD := build
SOURCES := source
INCLUDES := include

$(BUILD):
	@mkdir -p $@

.PHONY: all clean
all: $(BUILD)
	@echo "Configure devkitARM/devkitPro to build the Supremon GBA project."
clean:
	rm -rf $(BUILD)
