package com.oneclick.sms

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.view.View
import android.widget.RemoteViews

/**
 * Виджет размером с иконку: одно нажатие открывает окно подтверждения,
 * а не отправляет SMS сразу. Пока номер и текст не заданы, на иконке
 * горит оранжевая точка, а нажатие открывает настройки.
 */
class SmsWidgetProvider : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        appWidgetIds.forEach { widgetId ->
            updateWidget(context, appWidgetManager, widgetId)
        }
    }

    companion object {

        fun updateAll(context: Context) {
            val manager = AppWidgetManager.getInstance(context) ?: return
            val ids = manager.getAppWidgetIds(
                ComponentName(context, SmsWidgetProvider::class.java)
            )
            ids.forEach { widgetId -> updateWidget(context, manager, widgetId) }
        }

        private fun updateWidget(
            context: Context,
            manager: AppWidgetManager,
            widgetId: Int
        ) {
            val settings = AppSettings(context)
            val configured = settings.isConfigured
            val views = RemoteViews(context.packageName, R.layout.widget_sms)

            val openAppIntent = Intent(context, MainActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
            }
            val openAppPendingIntent = PendingIntent.getActivity(
                context,
                REQUEST_OPEN_APP,
                openAppIntent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )

            val confirmIntent = Intent(context, ConfirmSendActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            val confirmPendingIntent = PendingIntent.getActivity(
                context,
                REQUEST_CONFIRM,
                confirmIntent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )

            views.setOnClickPendingIntent(
                R.id.widget_root,
                if (configured) confirmPendingIntent else openAppPendingIntent
            )
            views.setViewVisibility(
                R.id.widget_badge,
                if (configured) View.GONE else View.VISIBLE
            )

            if (configured) {
                val client = settings.clientName.ifBlank {
                    context.getString(R.string.unknown_client)
                }
                views.setContentDescription(
                    R.id.widget_root,
                    context.getString(R.string.widget_content_description, client, settings.phone)
                )
            } else {
                views.setContentDescription(
                    R.id.widget_root,
                    context.getString(R.string.widget_not_configured_title)
                )
            }

            manager.updateAppWidget(widgetId, views)
        }

        private const val REQUEST_OPEN_APP = 1
        private const val REQUEST_CONFIRM = 2
    }
}
