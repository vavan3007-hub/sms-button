package com.oneclick.sms

import android.content.Context
import android.content.SharedPreferences

/**
 * Настройки приложения: имя клиента, номер телефона и текст сообщения.
 * Хранятся только на устройстве (SharedPreferences), никуда не передаются.
 */
class AppSettings(context: Context) {

    private val prefs: SharedPreferences =
        context.applicationContext.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)

    var clientName: String
        get() = prefs.getString(KEY_CLIENT_NAME, "").orEmpty()
        set(value) = prefs.edit().putString(KEY_CLIENT_NAME, value).apply()

    var phone: String
        get() = prefs.getString(KEY_PHONE, "").orEmpty()
        set(value) = prefs.edit().putString(KEY_PHONE, value).apply()

    var message: String
        get() = prefs.getString(KEY_MESSAGE, DEFAULT_MESSAGE).orEmpty()
        set(value) = prefs.edit().putString(KEY_MESSAGE, value).apply()

    val isConfigured: Boolean
        get() = phone.isNotBlank() && message.isNotBlank()

    fun save(clientName: String, phone: String, message: String) {
        prefs.edit()
            .putString(KEY_CLIENT_NAME, clientName)
            .putString(KEY_PHONE, phone)
            .putString(KEY_MESSAGE, message)
            .apply()
    }

    companion object {
        private const val PREFS_NAME = "sms_button_settings"
        private const val KEY_CLIENT_NAME = "client_name"
        private const val KEY_PHONE = "phone"
        private const val KEY_MESSAGE = "message"

        const val DEFAULT_MESSAGE =
            "Здравствуйте! Это сообщение отправлено с помощью приложения «SMS-кнопка»."
    }
}
