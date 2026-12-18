#---------------------------------------------------------------------------------
# Supremon GBA homebrew Makefile (devkitARM/devkitPro)
#---------------------------------------------------------------------------------
.SUFFIXES:
ifeq ($(strip $(DEVKITARM)),)
$(error "Please set DEVKITARM in your environment. Install devkitPro/devkitARM.")
endif
include $(DEVKITARM)/gba_rules

TARGET := supremon
BUILD := build
SOURCES := source
INCLUDES := include
CFILES := $(foreach dir,$(SOURCES),$(notdir $(wildcard $(dir)/*.c)))
OFILES := $(CFILES:.c=.o)
OFILES := $(addprefix $(BUILD)/,$(OFILES))
CFLAGS := -g -Wall -O2 -mthumb -mthumb-interwork
LDFLAGS :=

.PHONY: all clean
all: $(TARGET).gba

$(TARGET).gba: $(TARGET).elf
	$(OBJCOPY) -O binary $< $@
	$(GBAFIX) $@ -tSUPREMON

$(TARGET).elf: $(OFILES)
	$(CC) $(LDFLAGS) $(OFILES) $(LIBS) -o $@

$(BUILD)/%.o: $(SOURCES)/%.c
	@mkdir -p $(BUILD)
	$(CC) $(CFLAGS) $(INCLUDE) -c $< -o $@

clean:
	rm -rf $(BUILD) $(TARGET).elf $(TARGET).gba
