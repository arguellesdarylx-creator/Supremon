#---------------------------------------------------------------------------------
# Supremon GBA homebrew Makefile, based on the standard devkitPro GBA layout.
#---------------------------------------------------------------------------------
.SUFFIXES:
ifeq ($(strip $(DEVKITARM)),)
$(error "Please set DEVKITARM in your environment. Install devkitPro/devkitARM.")
endif

include $(DEVKITARM)/gba_rules

TARGET := supremon
BUILD := build
SOURCES := source
DATA := data
INCLUDES := include
LIBGBA := $(DEVKITPRO)/libgba
ARCH := -mthumb -mthumb-interwork
# Use recursive expansion so the INCLUDE value exported by the parent make
# is still applied when this Makefile is re-read from the build/ directory.
CFLAGS = -g -Wall -O2 $(ARCH) $(INCLUDE)
CXXFLAGS = $(CFLAGS) -fno-rtti -fno-exceptions
LDFLAGS := -g $(ARCH) -Wl,-Map,$(notdir $*).map
LIBS := -lgba
LIBDIRS :=

ifneq ($(BUILD),$(notdir $(CURDIR)))
export OUTPUT := $(CURDIR)/$(TARGET)
export VPATH := $(foreach dir,$(SOURCES) $(DATA),$(CURDIR)/$(dir))
export DEPSDIR := $(CURDIR)/$(BUILD)
CFILES := $(foreach dir,$(SOURCES),$(notdir $(wildcard $(dir)/*.c)))
OFILES := $(CFILES:.c=.o)
export OFILES := $(OFILES)
export INCLUDE := $(foreach dir,$(INCLUDES),-I$(CURDIR)/$(dir)) -I$(LIBGBA)/include
export LIBPATHS := -L$(LIBGBA)/lib
.PHONY: all clean
all: $(BUILD)
$(BUILD):
	@mkdir -p $@
	@$(MAKE) --no-print-directory -C $(BUILD) -f $(CURDIR)/Makefile
clean:
	@echo clean ...
	@rm -fr $(BUILD) $(TARGET).elf $(TARGET).gba
else
DEPENDS := $(OFILES:.o=.d)
$(OUTPUT).gba: $(OUTPUT).elf
-include $(DEPENDS)
endif
