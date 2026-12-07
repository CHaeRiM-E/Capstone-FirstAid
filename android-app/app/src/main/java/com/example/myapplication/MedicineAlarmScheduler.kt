package com.example.myapplication

import android.app.AlarmManager
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import androidx.core.app.NotificationCompat
import com.google.firebase.auth.FirebaseAuth
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale

object MedicineAlarmScheduler {
    private const val PREF = "medicine_alarm_schedule"
    private const val CHANNEL = "medicine_reminder_channel"
    private val validTime = Regex("(?:[01]\\d|2[0-3]):[0-5]\\d")

    fun update(context: Context, uid: String, id: String, map: Map<String, Any>) {
        val prefs = context.getSharedPreferences(PREF, Context.MODE_PRIVATE)
        val key = "$uid:$id"
        val old = try { JSONArray(prefs.getString(key, "[]") ?: "[]") } catch (_: Exception) { JSONArray() }
        for (i in 0 until old.length()) cancel(context, old.optString(i))
        val scheduled = JSONArray()
        val startString = map["scheduleStartDate"]?.toString().orEmpty()
        val start = try {
            SimpleDateFormat("yyyy-MM-dd", Locale.KOREA).apply { isLenient = false }.parse(startString)
        } catch (_: Exception) { null }
        val days = map["prescriptionDays"]?.toString()?.toIntOrNull() ?: 0
        val medicines = (map["medicines"] as? List<*>)?.mapNotNull { it as? Map<*, *> }.orEmpty()

        val active = medicines.filter { med ->
            val intakeStatus = med["intakeStatus"]?.toString()

            when {
                intakeStatus != null ->
                    intakeStatus == "복용 중"

                else ->
                    med["status"]?.toString() != "복용 완료"
            }
        }

        val perDrug = active.flatMap { med ->
            (med["reminderTimes"] as? List<*>)?.mapNotNull { it?.toString() }.orEmpty()
        }.filter { validTime.matches(it) }.distinct().sorted()
        val common = (map["reminderTimes"] as? List<*>)?.mapNotNull { it?.toString() }
            .orEmpty().filter { validTime.matches(it) }.distinct().sorted()
        val times = if (perDrug.isNotEmpty()) perDrug else common
        val isActive =
            map["status"]?.toString() != "복용 완료" &&
                    map["intakeStatus"]?.toString() != "복용 종료" &&
                    active.isNotEmpty()
        if (isActive && start != null && days in 1..365) {
            val day = Calendar.getInstance().apply { time = start }
            val am = context.getSystemService(Context.ALARM_SERVICE) as AlarmManager
            for (index in 0 until days) {
                for (time in times) {
                    val parts = time.split(":").map { it.toInt() }
                    val at = (day.clone() as Calendar).apply {
                        set(Calendar.HOUR_OF_DAY, parts[0]); set(Calendar.MINUTE, parts[1])
                        set(Calendar.SECOND, 0); set(Calendar.MILLISECOND, 0)
                    }
                    val delta = at.timeInMillis - System.currentTimeMillis()
                    // 14일 예약 창: 장기 처방은 앱 재실행 시 갱신 필요
                    if (delta <= 0 || delta > 14L * 24 * 60 * 60 * 1000) continue
                    val alarmKey = "$key:${SimpleDateFormat("yyyyMMdd", Locale.US).format(day.time)}:$time"
                    val intent = Intent(context, MedicineAlarmReceiver::class.java).apply {
                        data = Uri.parse("medalarm://${Uri.encode(alarmKey)}")
                        putExtra("uid", uid); putExtra("alarmKey", alarmKey)
                    }
                    val pi = PendingIntent.getBroadcast(context, 0, intent,
                        PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
                    if (Build.VERSION.SDK_INT >= 23) am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at.timeInMillis, pi)
                    else am.set(AlarmManager.RTC_WAKEUP, at.timeInMillis, pi)
                    scheduled.put(alarmKey)
                }
                day.add(Calendar.DAY_OF_MONTH, 1)
            }
        }
        val meta = JSONObject().apply {
            put("start", startString); put("days", days); put("times", JSONArray(times))
            put("uid", uid); put("id", id); put("active", isActive)
        }
        prefs.edit().putString(key, scheduled.toString()).putString("meta:$key", meta.toString()).apply()
    }

    fun cancelPrescription(context: Context, uid: String, id: String) {
        val prefs = context.getSharedPreferences(PREF, Context.MODE_PRIVATE)
        val key = "$uid:$id"
        val old = try { JSONArray(prefs.getString(key, "[]") ?: "[]") } catch (_: Exception) { JSONArray() }
        for (i in 0 until old.length()) cancel(context, old.optString(i))
        prefs.edit().remove(key).remove("meta:$key").apply()
    }

    fun restore(context: Context) {
        val prefs = context.getSharedPreferences(PREF, Context.MODE_PRIVATE)
        val uid = FirebaseAuth.getInstance().currentUser?.uid ?: return
        prefs.all.filterKeys { it.startsWith("meta:$uid:") }.values.forEach { value ->
            try {
                val data = JSONObject(value as String)
                val id = data.getString("id")
                val times = data.getJSONArray("times")
                val saved = (0 until times.length()).map { times.getString(it) }
                // 로컬 메타데이터에는 약별 완료 상태를 보관하지 않으므로
                // 실제 처방 상태를 서버에서 확인한 뒤 복원하는 편이 안전합니다.
                if (!data.optBoolean("active", true)) return@forEach
                update(context, uid, id, mapOf(
                    "scheduleStartDate" to data.getString("start"),
                    "prescriptionDays" to data.getInt("days"),
                    "reminderTimes" to saved,
                    "medicines" to listOf(mapOf("status" to "확인 필요", "reminderTimes" to saved))
                ))
            } catch (_: Exception) { }
        }
    }

    private fun cancel(context: Context, key: String) {
        val intent = Intent(context, MedicineAlarmReceiver::class.java).apply {
            data = Uri.parse("medalarm://${Uri.encode(key)}")
        }
        val pi = PendingIntent.getBroadcast(context, 0, intent,
            PendingIntent.FLAG_NO_CREATE or PendingIntent.FLAG_IMMUTABLE)
        if (pi != null) {
            (context.getSystemService(Context.ALARM_SERVICE) as AlarmManager).cancel(pi)
            pi.cancel()
        }
    }

    private fun createChannel(context: Context) {
        if (Build.VERSION.SDK_INT >= 26) {
            val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            manager.createNotificationChannel(NotificationChannel(CHANNEL, "복약 알림", NotificationManager.IMPORTANCE_DEFAULT))
        }
    }

    fun notify(context: Context, key: String) {
        createChannel(context)
        val pi = PendingIntent.getActivity(context, 0,
            Intent(context, MedicineCheckActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val note = NotificationCompat.Builder(context, CHANNEL)
            .setSmallIcon(android.R.drawable.ic_dialog_info)
            .setContentTitle("💊 복약 시간이에요")
            .setContentText("약봉투의 복용 지시를 확인하고 복약 여부를 기록해 주세요.")
            .setContentIntent(pi).setAutoCancel(true).build()
        if (Build.VERSION.SDK_INT < 33 ||
            androidx.core.content.ContextCompat.checkSelfPermission(context, android.Manifest.permission.POST_NOTIFICATIONS) ==
            android.content.pm.PackageManager.PERMISSION_GRANTED) {
            (context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager).notify(key.hashCode(), note)
        }
    }
}

class MedicineAlarmReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val uid = intent.getStringExtra("uid") ?: return
        if (FirebaseAuth.getInstance().currentUser?.uid != uid) return
        MedicineAlarmScheduler.notify(context, intent.getStringExtra("alarmKey") ?: "medicine")
    }
}

class MedicineBootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == Intent.ACTION_BOOT_COMPLETED ||
            intent.action == Intent.ACTION_MY_PACKAGE_REPLACED) {
            MedicineAlarmScheduler.restore(context)
        }
    }
}
