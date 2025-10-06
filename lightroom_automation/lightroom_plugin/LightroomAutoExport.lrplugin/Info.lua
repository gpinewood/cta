return {
    LrSdkVersion = 6.0,
    LrSdkMinimumVersion = 6.0,
    LrPluginName = "Lightroom Auto Export",
    LrPluginIdentifier = "com.auto-export.lightroom-automation",
    LrPluginInfoUrl = "https://github.com/example/lightroom-automation",
    LrPluginHelpUrl = "https://github.com/example/lightroom-automation/wiki",

    -- Load the main script to start the background task
    LrInitPlugin = "Main.lua",

    -- Provide a settings screen in the Plug-in Manager
    LrPluginInfoProvider = "PluginInfo.lua",

    VERSION = {
        major = 1,
        minor = 0,
        revision = 0,
        build = 1,
    },
}