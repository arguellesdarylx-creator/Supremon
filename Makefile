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
# The devkitARM compiler driver must perform linking, not the host system ld.
CFLAGS = -g -Wall -O2 -mcpu=arm7tdmi -mtune=arm7tdmi $(ARCH) $(INCLUDE)
CXXFLAGS = $(CFLAGS) -fno-rtti -fno-exceptions
# Recursive assignment keeps the target filename available for the map name.
LDFLAGS = -g $(ARCH) -Wl,-Map,$(notdir $@).map
LIBS := -lgba
LIBDIRS :=

ifneq ($(BUILD),$(notdir $(CURDIR)))
export OUTPUT := $(CURDIR)/$(TARGET)
export VPATH := $(foreach dir,$(SOURCES) $(DATA),$(CURDIR)/$(dir))
export DEPSDIR := $(CURDIR)/$(BUILD)
CFILES := $(foreach dir,$(SOURCES),$(notdir $(wildcard $(dir)/*.c)))
CPPFILES := $(foreach dir,$(SOURCES),$(notdir $(wildcard $(dir)/*.cpp)))
OFILES := $(CPPFILES:.cpp=.o) $(CFILES:.c=.o)
# Select the GCC driver for linking, as in the official devkitPro GBA template.
ifneq ($(strip $(CPPFILES)),)
export LD := $(CXX)
else
export LD := $(CC)
endif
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
$(OUTPUT).elf: $(OFILES) $(LIBGBA)/lib/libgba.a
-include $(DEPENDS)
endif
