package com.iot.smartgarden.smart_garden_app

import android.content.Intent
import android.os.Bundle
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    companion object {
        private const val CHANNEL = "com.iot.smartgarden/app_actions"
    }

    private var methodChannel: MethodChannel? = null
    private var pendingFeature: String? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        extractFeature(intent)?.let { pendingFeature = it }
    }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        methodChannel = MethodChannel(flutterEngine.dartExecutor.binaryMessenger, CHANNEL).apply {
            setMethodCallHandler { call, result ->
                when (call.method) {
                    "getInitialFeature" -> {
                        result.success(pendingFeature)
                        pendingFeature = null
                    }
                    else -> result.notImplemented()
                }
            }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        val feature = extractFeature(intent)
        if (feature != null) {
            if (methodChannel != null) {
                methodChannel?.invokeMethod("onFeatureIntent", feature)
            } else {
                pendingFeature = feature
            }
        }
    }

    private fun extractFeature(intent: Intent?): String? {
        if (intent == null) return null
        val direct = intent.getStringExtra("feature")
            ?: intent.getStringExtra("actions.intent.extra.FEATURE")
            ?: intent.data?.getQueryParameter("feature")
        return direct?.trim()?.takeIf { it.isNotEmpty() }
    }
}
