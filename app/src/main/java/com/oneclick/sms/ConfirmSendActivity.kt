package com.oneclick.sms

import android.Manifest
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.oneclick.sms.databinding.ActivityConfirmBinding

/**
 * Окно подтверждения: показывает клиента, номер и текст,
 * отправляет SMS только после нажатия «Отправить».
 */
class ConfirmSendActivity : AppCompatActivity() {

    private lateinit var binding: ActivityConfirmBinding
    private var sending = false

    private val requestSmsPermission =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
            if (granted) {
                sendMessage()
            } else {
                Toast.makeText(this, R.string.permission_denied, Toast.LENGTH_LONG).show()
                if (!shouldShowRequestPermissionRationale(Manifest.permission.SEND_SMS)) {
                    showPermissionSettingsDialog()
                }
            }
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityConfirmBinding.inflate(layoutInflater)
        setContentView(binding.root)

        if (!bindSettings()) return

        binding.btnSend.setOnClickListener { startSending() }
        binding.btnCancel.setOnClickListener { finish() }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        if (!sending) {
            bindSettings()
        }
    }

    /**
     * Заполняет окно актуальными настройками.
     * @return false, если настройки не заполнены (тогда открываются настройки).
     */
    private fun bindSettings(): Boolean {
        val settings = AppSettings(this)
        if (!settings.isConfigured) {
            startActivity(Intent(this, MainActivity::class.java))
            finish()
            return false
        }

        binding.tvClientName.text =
            settings.clientName.ifBlank { getString(R.string.unknown_client) }
        binding.tvPhone.text = settings.phone
        binding.tvMessage.text = settings.message
        binding.tvParts.text = getString(
            R.string.parts_info,
            SmsSender.countParts(this, settings.message),
            settings.message.length
        )
        return true
    }

    private fun startSending() {
        if (sending) return
        if (SmsSender.isPermissionGranted(this)) {
            sendMessage()
        } else {
            requestSmsPermission.launch(Manifest.permission.SEND_SMS)
        }
    }

    private fun sendMessage() {
        if (sending) return
        sending = true
        setBusy(true)

        val settings = AppSettings(this)
        try {
            SmsSender.send(this, settings.phone, settings.message)
            Toast.makeText(
                this,
                getString(R.string.sent_to, settings.phone),
                Toast.LENGTH_LONG
            ).show()
            setResult(RESULT_OK)
            finish()
        } catch (t: Throwable) {
            sending = false
            setBusy(false)
            MaterialAlertDialogBuilder(this)
                .setTitle(R.string.send_failed_title)
                .setMessage(t.localizedMessage ?: getString(R.string.send_failed_message))
                .setPositiveButton(android.R.string.ok, null)
                .show()
        }
    }

    private fun setBusy(busy: Boolean) {
        binding.btnSend.isEnabled = !busy
        binding.btnCancel.isEnabled = !busy
        binding.btnSend.setText(if (busy) R.string.sending else R.string.btn_send)
    }

    private fun showPermissionSettingsDialog() {
        MaterialAlertDialogBuilder(this)
            .setTitle(R.string.permission_settings_title)
            .setMessage(R.string.permission_settings_message)
            .setPositiveButton(R.string.btn_open_settings) { _, _ ->
                val intent = Intent(
                    Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                    Uri.fromParts("package", packageName, null)
                )
                runCatching { startActivity(intent) }
            }
            .setNegativeButton(R.string.btn_cancel, null)
            .show()
    }
}
