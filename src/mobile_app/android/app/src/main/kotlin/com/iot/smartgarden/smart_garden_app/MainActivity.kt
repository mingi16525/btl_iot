package com.iot.smartgarden.smart_garden_app

import android.content.Intent
import android.os.Bundle
import androidx.core.content.pm.ShortcutInfoCompat
import androidx.core.content.pm.ShortcutManagerCompat
import androidx.core.graphics.drawable.IconCompat
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    companion object {
        private const val CHANNEL = "com.iot.smartgarden/app_actions"
        private const val BII_OPEN_APP_FEATURE = "actions.intent.OPEN_APP_FEATURE"
        private val KNOWN_SHORTCUT_IDS = setOf(
            "pump_on",
            "pump_off",
            "fan_on",
            "fan_off",
            "led_on",
            "led_off",
            "mode_auto",
            "mode_manual",
        )
    }

    private data class AssistantShortcutSpec(
        val id: String,
        val rank: Int,
        val shortLabelRes: Int,
        val longLabelRes: Int,
        val synonyms: List<String>,
    )

    private var methodChannel: MethodChannel? = null
    private var pendingFeature: String? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        pushAllAssistantDynamicShortcuts()
        extractFeature(intent)?.let { feature ->
            pendingFeature = feature
            reportShortcutUsageIfKnown(feature)
        }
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
            reportShortcutUsageIfKnown(feature)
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

    private fun reportShortcutUsageIfKnown(feature: String) {
        val normalized = feature.trim().lowercase()
        if (normalized in KNOWN_SHORTCUT_IDS) {
            try {
                ShortcutManagerCompat.reportShortcutUsed(this, normalized)
            } catch (_: Exception) {
                // Bỏ qua nếu thiết bị hạn chế ShortcutManager
            }
        }
    }

    /**
     * Đẩy toàn bộ 8 lệnh điều khiển qua Jetpack core-google-shortcuts (pushDynamicShortcut)
     * với setLongLived(true) và addCapabilityBinding(OPEN_APP_FEATURE) để cả 8 lệnh
     * đều có categories={actions.intent.OPEN_APP_FEATURE} trên Google Assistant Shortcuts.
     */
    private fun pushAllAssistantDynamicShortcuts() {
        // Đẩy các lệnh phụ trước, các lệnh chính sau để menu nhấn giữ icon luôn ưu tiên các lệnh hay dùng nhất
        val specs = listOf(
            AssistantShortcutSpec(
                id = "mode_manual",
                rank = 7,
                shortLabelRes = R.string.shortcut_mode_manual,
                longLabelRes = R.string.shortcut_mode_manual_long,
                synonyms = listOf(
                    "Chế độ thủ công",
                    "Bật thủ công",
                    "Chuyển chế độ thủ công",
                    "Chế độ MANUAL",
                    "mode_manual",
                    "manual mode",
                ),
            ),
            AssistantShortcutSpec(
                id = "mode_auto",
                rank = 6,
                shortLabelRes = R.string.shortcut_mode_auto,
                longLabelRes = R.string.shortcut_mode_auto_long,
                synonyms = listOf(
                    "Chế độ tự động",
                    "Bật tự động",
                    "Chuyển chế độ tự động",
                    "Bật chế độ AUTO",
                    "mode_auto",
                    "auto mode",
                ),
            ),
            AssistantShortcutSpec(
                id = "fan_off",
                rank = 5,
                shortLabelRes = R.string.shortcut_fan_off,
                longLabelRes = R.string.shortcut_fan_off_long,
                synonyms = listOf(
                    "Tắt quạt",
                    "Tắt quạt vườn",
                    "Tắt quạt tản nhiệt",
                    "Ngừng quạt",
                    "fan_off",
                    "turn off fan",
                ),
            ),
            AssistantShortcutSpec(
                id = "fan_on",
                rank = 4,
                shortLabelRes = R.string.shortcut_fan_on,
                longLabelRes = R.string.shortcut_fan_on_long,
                synonyms = listOf(
                    "Bật quạt",
                    "Bật quạt vườn",
                    "Bật quạt tản nhiệt",
                    "Mở quạt",
                    "fan_on",
                    "turn on fan",
                ),
            ),
            AssistantShortcutSpec(
                id = "led_off",
                rank = 3,
                shortLabelRes = R.string.shortcut_led_off,
                longLabelRes = R.string.shortcut_led_off_long,
                synonyms = listOf(
                    "Tắt đèn",
                    "Tắt đèn vườn",
                    "Tắt đèn quang hợp",
                    "Tắt đèn LED",
                    "led_off",
                    "turn off light",
                ),
            ),
            AssistantShortcutSpec(
                id = "led_on",
                rank = 2,
                shortLabelRes = R.string.shortcut_led_on,
                longLabelRes = R.string.shortcut_led_on_long,
                synonyms = listOf(
                    "Bật đèn",
                    "Bật đèn vườn",
                    "Bật đèn quang hợp",
                    "Bật đèn LED",
                    "Mở đèn",
                    "led_on",
                    "turn on light",
                ),
            ),
            AssistantShortcutSpec(
                id = "pump_off",
                rank = 1,
                shortLabelRes = R.string.shortcut_pump_off,
                longLabelRes = R.string.shortcut_pump_off_long,
                synonyms = listOf(
                    "Tắt máy bơm",
                    "Tắt bơm",
                    "Ngừng tưới",
                    "Ngừng tưới cây",
                    "Dừng máy bơm",
                    "pump_off",
                    "stop pump",
                ),
            ),
            AssistantShortcutSpec(
                id = "pump_on",
                rank = 0,
                shortLabelRes = R.string.shortcut_pump_on,
                longLabelRes = R.string.shortcut_pump_on_long,
                synonyms = listOf(
                    "Tưới cây",
                    "Tưới cây 5 giây",
                    "Bật máy bơm",
                    "Bật bơm",
                    "Bật bơm nước",
                    "Tưới nước",
                    "pump_on",
                    "water plants",
                ),
            ),
        )

        val icon = IconCompat.createWithResource(this, R.mipmap.ic_launcher)
        for (spec in specs) {
            try {
                val actionIntent = Intent(Intent.ACTION_VIEW).apply {
                    setClassName(packageName, MainActivity::class.java.name)
                    putExtra("feature", spec.id)
                }
                val shortcut = ShortcutInfoCompat.Builder(this, spec.id)
                    .setShortLabel(getString(spec.shortLabelRes))
                    .setLongLabel(getString(spec.longLabelRes))
                    .setIcon(icon)
                    .setRank(spec.rank)
                    .setIntent(actionIntent)
                    .setLongLived(true)
                    .addCapabilityBinding(BII_OPEN_APP_FEATURE, "feature", spec.synonyms)
                    .build()
                ShortcutManagerCompat.pushDynamicShortcut(this, shortcut)
            } catch (_: Exception) {
                // Tránh crash nếu ROM nhà sản xuất giới hạn dynamic shortcut
            }
        }
    }
}
