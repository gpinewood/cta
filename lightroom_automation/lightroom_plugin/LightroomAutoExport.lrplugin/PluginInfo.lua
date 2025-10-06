-- PluginInfo.lua
-- Provides the settings UI for the plugin in the Lightroom Plug-in Manager.

local LrView = require "LrView"
local LrDialogs = require "LrDialogs"
local LrPrefs = require "LrPrefs"

-- Preference keys
local PREFS_KEY = "LightroomAutoExport"
local EXPORT_PATH_KEY = "exportPath"
local EXPORT_PRESET_KEY = "exportPresetName"
local ENABLED_KEY = "enabled"

local prefs = LrPrefs.namespace(PREFS_KEY)

-- Main function to build and return the settings sections
function pluginInfo()
    return {
        sections = {
            {
                title = "Auto Export Settings",
                -- We will build the view for this section
                view = LrView.osAgnostic(
                    function(f, bind)
                        local c = f:column {
                            spacing = f:control_spacing(),
                            bind_to_object = bind,
                        }

                        -- 1. Enable/Disable Checkbox
                        c:add_child(f:checkbox {
                            title = "Enable Auto Export",
                            value = bind.enabled,
                        })

                        -- 2. Export Path
                        c:add_child(f:row {
                            spacing = f:label_spacing(),
                            f:static_text {
                                title = "Export Folder Path:",
                                width = LrView.share "label_width",
                            },
                            f:text_field {
                                width = 300,
                                value = bind.exportPath,
                            }
                        })

                        -- 3. Export Preset Name
                        c:add_child(f:row {
                            spacing = f:label_spacing(),
                            f:static_text {
                                title = "Export Preset Name:",
                                width = LrView.share "label_width",
                            },
                            f:text_field {
                                width = 300,
                                value = bind.exportPresetName,
                            }
                        })

                        -- 4. Help Text
                        c:add_child(f:static_text {
                            title = "Note: The plug-in periodically scans for new photos. " ..
                                    "Ensure the preset exists and the path is correct. " ..
                                    "Restart Lightroom after changing settings.",
                            font = "<system/small>",
                        })

                        return c
                    end
                )
            },
        }
    }
end

-- Called when the plugin manager needs to read the current settings
function LrPluginInfoProvider.getSections(factory, property_table)
    property_table.enabled = prefs:get(ENABLED_KEY, true)
    property_table.exportPath = prefs:get(EXPORT_PATH_KEY, "")
    property_table.exportPresetName = prefs:get(EXPORT_PRESET_KEY, "MyExportPreset")
    return pluginInfo().sections
end

-- Called when the user clicks "Save" in the plugin manager
function LrPluginInfoProvider.putSections(factory, property_table)
    prefs:set(ENABLED_KEY, property_table.enabled)
    prefs:set(EXPORT_PATH_KEY, property_table.exportPath)
    prefs:set(EXPORT_PRESET_KEY, property_table.exportPresetName)
end