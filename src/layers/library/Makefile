BUILD_ARTIFACTS_DIR = $(ARTIFACTS_DIR)/nodejs/node_modules

build-libraryLayer: 
	@find $(CURDIR) -mindepth 1 -type d -printf '%P\n' \
		| xargs -I % mkdir -p $(BUILD_ARTIFACTS_DIR)/%
	@find $(CURDIR) -mindepth 2 -type f -printf '%P\n' \
	    | xargs -I % cp $(CURDIR)/% $(BUILD_ARTIFACTS_DIR)/%