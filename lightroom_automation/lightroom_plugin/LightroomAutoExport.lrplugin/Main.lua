-- Main.lua
-- Core logic for the auto-export background task.

local LrApplication = require 'LrApplication'
local LrCatalog = require 'LrCatalog'
local LrTasks = require 'LrTasks'
local LrPrefs = require 'LrPrefs'
local LrLogger = require 'LrLogger'
local LrExportSession = require 'LrExportSession'
local LrFunctionContext = require 'LrFunctionContext'

-- Setup logger for debugging. The log file can be found in:
-- On Mac: ~/Library/Application Support/Adobe/Lightroom/Logs/
-- On Windows: %APPDATA%\Adobe\Lightroom\Logs\
local log = LrLogger('LightroomAutoExport')
log:enable("logfile")

-- Preference keys (must match PluginInfo.lua)
local PREFS_KEY = "LightroomAutoExport"
local EXPORT_PATH_KEY = "exportPath"
local EXPORT_PRESET_KEY = "exportPresetName"
local ENABLED_KEY = "enabled"
local EXPORTED_PHOTOS_KEY = "exportedPhotoUuids" -- Store UUIDs of exported photos

local prefs = LrPrefs.namespace(PREFS_KEY)

-- The main function that scans for new photos and exports them.
local function scanAndExport()
    log:info("Starting scan for new photos...")

    -- Get settings from the Plug-in Manager
    local exportPath = prefs:get(EXPORT_PATH_KEY)
    local exportPresetName = prefs:get(EXPORT_PRESET_KEY)

    -- Validate settings
    if not exportPath or exportPath == "" then
        log:warn("Export path is not configured in Plug-in Manager. Aborting scan.")
        return
    end
    if not exportPresetName or exportPresetName == "" then
        log:warn("Export preset name is not configured. Aborting scan.")
        return
    end

    -- Get all photos from the current catalog
    local catalog = LrApplication.activeCatalog()
    local allPhotos = catalog:getAllPhotos()
    if #allPhotos == 0 then
        log:info("No photos found in the catalog.")
        return
    end

    -- Retrieve the set of UUIDs for photos that have already been exported
    local exportedUuids = prefs:get(EXPORTED_PHOTOS_KEY, {})
    local exportedUuidsSet = {}
    for _, uuid in ipairs(exportedUuids) do
        exportedUuidsSet[uuid] = true
    end

    -- Identify photos that are new (i.e., not in our exported set)
    local photosToExport = {}
    for _, photo in ipairs(allPhotos) do
        local uuid = photo:getRawMetadata('uuid')
        if uuid and not exportedUuidsSet[uuid] then
            table.insert(photosToExport, photo)
        end
    end

    if #photosToExport == 0 then
        log:info("No new photos to export.")
        return
    end

    log:info(string.format("Found %d new photos to export.", #photosToExport))

    -- Begin the export process
    local exportSession = LrExportSession {
        photosToExport = photosToExport,
        destinationPath = exportPath,
        exportPreset = exportPresetName
    }

    local status, message = exportSession:doExport()

    -- If export was successful, update our record of exported photos
    if status == "ok" then
        log:info("Export completed successfully.")
        for _, photo in ipairs(photosToExport) do
            local uuid = photo:getRawMetadata('uuid')
            if uuid and not exportedUuidsSet[uuid] then
                table.insert(exportedUuids, uuid)
                exportedUuidsSet[uuid] = true -- Ensure no duplicates in this run
            end
        end
        prefs:set(EXPORTED_PHOTOS_KEY, exportedUuids)
        log:info("Updated list of exported photos.")
    else
        log:error(string.format("Export failed: %s", message))
    end
end

-- This function wraps the main logic in a task that runs periodically.
local function periodicTask()
    LrFunctionContext.callWithContext('periodicTask', function()
        -- Run the main logic
        scanAndExport()

        -- Check if the plugin is still enabled before rescheduling
        local enabled = prefs:get(ENABLED_KEY, true)
        if enabled then
            -- Schedule the next run after a delay (e.g., 60 seconds)
            log:info("Scheduling next scan in 60 seconds.")
            LrTasks.callAfter(periodicTask, 60)
        else
            log:info("Plugin is disabled. Stopping periodic task.")
        end
    end)
end

-- This is the entry point called by Lightroom when the plugin is initialized.
-- It waits a few seconds for Lightroom to settle, then starts the background task.
LrTasks.callAfter(function()
    log:info("Lightroom Auto Export plug-in initialized.")
    local enabled = prefs:get(ENABLED_KEY, true)
    if enabled then
        log:info("Starting background task...")
        periodicTask()
    else
        log:info("Plugin is disabled on startup. Go to Plug-in Manager to enable it.")
    end
end, 20) -- Wait 20 seconds after startup.