package com.oneclick.sms

import android.Manifest
import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.widget.doAfterTextChanged
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.oneclick.sms.databinding.ActivityMainBinding

/**
 * Главный экран: настройки получателя и текста, разрешение на SMS,
 * добавление виджета на главный экран.
 */
class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var settings: AppSettings

    private val requestSmsPermission =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
            updatePermissionState()
            if (granted) {
                toast(getString(R.string.permission_granted))
            } else {
                toast(getString(R.string.permission_denied))
                if (!shouldShowRequestPermissionRationale(Manifest.permission.SEND_SMS)) {
                    showPermissionSettingsDialog()
                }
            }
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        settings = AppSettings(this)

        binding.etClient.setText(settings.clientName)
        binding.etPhone.setText(settings.phone)
        binding.etMessage.setText(settings.message)
        binding.etMessage.doAfterTextChanged { updateCounter() }
        updateCounter()

        binding.btnSave.setOnClickListener { saveSettings(showConfirmation = true) }
        binding.btnTest.setOnClickListener {
            if (saveSettings(showConfirmation = false)) {
                startActivity(Intent(this, ConfirmSendActivity::class.java))
            }
        }
        binding.btnGrant.setOnClickListener { requestPermission() }
        binding.btnPinWidget.setOnClickListener { requestPinWidget() }
    }

    override fun onResume() {
        super.onResume()
        updatePermissionState()
    }

    private fun updateCounter() {
        val text = binding.etMessage.text?.toString().orEmpty()
        val parts = SmsSender.countParts(this, text)
        binding.tvCounter.text = getString(R.string.counter_format, text.length, parts)
    }

    private fun updatePermissionState() {
        val granted = SmsSender.isPermissionGranted(this)
        binding.tvPermissionStatus.setText(
            if (granted) R.string.permission_granted_status else R.string.permission_denied_status
        )
        binding.btnGrant.isEnabled = !granted
        binding.btnGrant.setText(
            if (granted) R.string.permission_ok_button else R.string.btn_grant
        )
    }

    private fun saveSettings(showConfirmation: Boolean): Boolean {
        val clientName = binding.etClient.text?.toString()?.trim().orEmpty()
        val phone = PhoneNumbers.normalize(binding.etPhone.text?.toString().orEmpty())
        val message = binding.etMessage.text?.toString()?.trim().orEmpty()

        var valid = true
        if (PhoneNumbers.isValid(phone)) {
            binding.tilPhone.error = null
        } else {
            binding.tilPhone.error = getString(R.string.error_phone)
            valid = false
        }

        when {
            message.isEmpty() -> {
                binding.tilMessage.error = getString(R.string.error_message)
                valid = false
            }
            message.length > MAX_MESSAGE_LENGTH -> {
                binding.tilMessage.error =
                    getString(R.string.error_message_too_long, MAX_MESSAGE_LENGTH)
                valid = false
            }
            else -> binding.tilMessage.error = null
        }

        if (!valid) return false

        settings.save(clientName = clientName, phone = phone, message = message)
        if (binding.etPhone.text?.toString() != phone) {
            binding.etPhone.setText(phone)
        }
        updateCounter()
        SmsWidgetProvider.updateAll(this)
        if (showConfirmation) {
            toast(getString(R.string.saved))
        }
        return true
    }

    private fun requestPermission() {
        if (SmsSender.isPermissionGranted(this)) {
            toast(getString(R.string.permission_granted))
            return
        }
        if (shouldShowRequestPermissionRationale(Manifest.permission.SEND_SMS)) {
            MaterialAlertDialogBuilder(this)
                .setTitle(R.string.permission_rationale_title)
                .setMessage(R.string.permission_rationale_message)
                .setPositiveButton(R.string.btn_allow) { _, _ ->
                    requestSmsPermission.launch(Manifest.permission.SEND_SMS)
                }
                .setNegativeButton(R.string.btn_cancel, null)
                .show()
        } else {
            requestSmsPermission.launch(Manifest.permission.SEND_SMS)
        }
    }

    private fun showPermissionSettingsDialog() {
        MaterialAlertDialogBuilder(this)
            .setTitle(R.string.permission_settings_title)
            .setMessage(R.string.permission_settings_message)
            .setPositiveButton(R.string.btn_open_settings) { _, _ -> openAppSettings() }
            .setNegativeButton(R.string.btn_cancel, null)
            .show()
    }

    private fun openAppSettings() {
        val intent = Intent(
            Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
            Uri.fromParts("package", packageName, null)
        )
        runCatching { startActivity(intent) }
    }

    private fun requestPinWidget() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = getSystemService(AppWidgetManager::class.java)
            if (manager != null && manager.isRequestPinAppWidgetSupported) {
                val provider = ComponentName(this, SmsWidgetProvider::class.java)
                manager.requestPinAppWidget(provider, null, null)
                toast(getString(R.string.widget_pin_requested))
                return
            }
        }
        MaterialAlertDialogBuilder(this)
            .setTitle(R.string.widget_pin_dialog_title)
            .setMessage(R.string.widget_pin_manual)
            .setPositiveButton(android.R.string.ok, null)
            .show()
    }

    private fun toast(text: String) {
        Toast.makeText(this, text, Toast.LENGTH_SHORT).show()
    }

    companion object {
        private const val MAX_MESSAGE_LENGTH = 500
    }
}
