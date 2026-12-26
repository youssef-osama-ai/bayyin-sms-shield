package com.aie241.smsshield.sms_shield_app

import android.content.BroadcastReceiver
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.os.Handler
import android.os.Looper
import android.provider.Telephony

class SmsReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val action = intent.action ?: return
        if (action != Telephony.Sms.Intents.SMS_DELIVER_ACTION &&
            action != Telephony.Sms.Intents.SMS_RECEIVED_ACTION
        ) {
            return
        }

        val messages = Telephony.Sms.Intents.getMessagesFromIntent(intent)
        if (messages.isNullOrEmpty()) return

        val sender = messages[0].displayOriginatingAddress ?: "Unknown"
        val fullBody = messages.joinToString(separator = "") { it.displayMessageBody ?: "" }
        val timestamp = messages[0].timestampMillis

        // If we are the Default SMS App receiving SMS_DELIVER, persist to Android SMS Inbox
        if (action == Telephony.Sms.Intents.SMS_DELIVER_ACTION) {
            try {
                val values = ContentValues().apply {
                    put(Telephony.Sms.ADDRESS, sender)
                    put(Telephony.Sms.BODY, fullBody)
                    put(Telephony.Sms.DATE, timestamp)
                    put(Telephony.Sms.READ, 0)
                }
                context.contentResolver.insert(Telephony.Sms.Inbox.CONTENT_URI, values)
            } catch (_: Exception) {
                // Ignore if system denies write when not default handler
            }
        }

        // Stream live SMS to Flutter UI on main thread
        Handler(Looper.getMainLooper()).post {
            MainActivity.smsEventSink?.success(
                mapOf(
                    "id" to "live_$timestamp",
                    "sender" to sender,
                    "body" to fullBody,
                    "timestamp" to timestamp
                )
            )
        }
    }
}
