package com.aie241.smsshield.sms_shield_app

import android.Manifest
import android.app.role.RoleManager
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.provider.Telephony
import android.telephony.SmsManager
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.EventChannel
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    companion object {
        const val METHOD_CHANNEL = "com.aie241.smsshield/sms"
        const val EVENT_CHANNEL = "com.aie241.smsshield/sms_stream"
        const val PERM_REQUEST_CODE = 1042
        const val ROLE_REQUEST_CODE = 1043
        var smsEventSink: EventChannel.EventSink? = null
    }

    private var pendingPermissionResult: MethodChannel.Result? = null

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)

        EventChannel(flutterEngine.dartExecutor.binaryMessenger, EVENT_CHANNEL)
            .setStreamHandler(object : EventChannel.StreamHandler {
                override fun onListen(arguments: Any?, events: EventChannel.EventSink?) {
                    smsEventSink = events
                }

                override fun onCancel(arguments: Any?) {
                    smsEventSink = null
                }
            })

        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, METHOD_CHANNEL)
            .setMethodCallHandler { call, result ->
                when (call.method) {
                    "hasSmsPermission" -> result.success(hasSmsPermissions())
                    "requestSmsPermission" -> {
                        if (hasSmsPermissions()) {
                            result.success(true)
                        } else {
                            pendingPermissionResult = result
                            ActivityCompat.requestPermissions(
                                this,
                                arrayOf(
                                    Manifest.permission.READ_SMS,
                                    Manifest.permission.RECEIVE_SMS,
                                    Manifest.permission.SEND_SMS
                                ),
                                PERM_REQUEST_CODE
                            )
                        }
                    }
                    "isDefaultSmsApp" -> {
                        val defaultPkg = Telephony.Sms.getDefaultSmsPackage(this)
                        result.success(defaultPkg == packageName)
                    }
                    "requestDefaultSmsApp" -> {
                        requestDefaultSmsRole()
                        result.success(true)
                    }
                    "getInboxMessages" -> {
                        val limit = call.argument<Int>("limit") ?: 40
                        if (!hasSmsPermissions()) {
                            result.error("NO_PERMISSION", "SMS read permission not granted", null)
                        } else {
                            result.success(readInboxMessages(limit))
                        }
                    }
                    "sendSms" -> {
                        val address = call.argument<String>("address") ?: ""
                        val body = call.argument<String>("body") ?: ""
                        if (address.isBlank() || body.isBlank()) {
                            result.error("INVALID_ARGS", "Address and body are required", null)
                        } else if (!hasSmsPermissions()) {
                            result.error("NO_PERMISSION", "SMS send permission not granted", null)
                        } else {
                            try {
                                val manager = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                                    getSystemService(SmsManager::class.java)
                                } else {
                                    @Suppress("DEPRECATION")
                                    SmsManager.getDefault()
                                }
                                val parts = manager.divideMessage(body)
                                manager.sendMultipartTextMessage(address, null, parts, null, null)
                                result.success(true)
                            } catch (e: Exception) {
                                result.error("SEND_FAILED", e.message, null)
                            }
                        }
                    }
                    else -> result.notImplemented()
                }
            }
    }

    private fun hasSmsPermissions(): Boolean {
        val read = ContextCompat.checkSelfPermission(this, Manifest.permission.READ_SMS) == PackageManager.PERMISSION_GRANTED
        val recv = ContextCompat.checkSelfPermission(this, Manifest.permission.RECEIVE_SMS) == PackageManager.PERMISSION_GRANTED
        return read && recv
    }

    private fun requestDefaultSmsRole() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val roleManager = getSystemService(RoleManager::class.java)
            if (roleManager != null && roleManager.isRoleAvailable(RoleManager.ROLE_SMS) && !roleManager.isRoleHeld(RoleManager.ROLE_SMS)) {
                val intent = roleManager.createRequestRoleIntent(RoleManager.ROLE_SMS)
                @Suppress("DEPRECATION")
                startActivityForResult(intent, ROLE_REQUEST_CODE)
            }
        } else {
            val intent = Intent(Telephony.Sms.Intents.ACTION_CHANGE_DEFAULT)
            intent.putExtra(Telephony.Sms.Intents.EXTRA_PACKAGE_NAME, packageName)
            startActivity(intent)
        }
    }

    private fun readInboxMessages(limit: Int): List<Map<String, Any>> {
        val list = mutableListOf<Map<String, Any>>()
        val cursor = contentResolver.query(
            Telephony.Sms.Inbox.CONTENT_URI,
            arrayOf(
                Telephony.Sms._ID,
                Telephony.Sms.ADDRESS,
                Telephony.Sms.BODY,
                Telephony.Sms.DATE
            ),
            null,
            null,
            "${Telephony.Sms.DATE} DESC"
        )
        cursor?.use { c ->
            val idIdx = c.getColumnIndexOrThrow(Telephony.Sms._ID)
            val addrIdx = c.getColumnIndexOrThrow(Telephony.Sms.ADDRESS)
            val bodyIdx = c.getColumnIndexOrThrow(Telephony.Sms.BODY)
            val dateIdx = c.getColumnIndexOrThrow(Telephony.Sms.DATE)
            while (c.moveToNext() && list.size < limit) {
                list.add(
                    mapOf(
                        "id" to c.getString(idIdx),
                        "sender" to (c.getString(addrIdx) ?: "Unknown"),
                        "body" to (c.getString(bodyIdx) ?: ""),
                        "timestamp" to c.getLong(dateIdx)
                    )
                )
            }
        }
        return list
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == PERM_REQUEST_CODE) {
            val granted = grantResults.isNotEmpty() && grantResults.all { it == PackageManager.PERMISSION_GRANTED }
            pendingPermissionResult?.success(granted)
            pendingPermissionResult = null
        }
    }
}
