
package com.example.myapplication

import android.content.Intent
import android.os.Bundle
import android.text.InputType
import android.view.ViewGroup
import android.widget.Button
import android.widget.CheckBox
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.FirebaseFirestore

class MyInfoActivity : AppCompatActivity() {

    private lateinit var txtAllergy: TextView
    private lateinit var txtDisease: TextView
    private lateinit var txtMedicine: TextView
    private lateinit var txtPrescriptionMedicines: TextView
    private lateinit var txtGuardian: TextView
    private lateinit var txtEmergencyContact: TextView

    private lateinit var auth: FirebaseAuth
    private lateinit var db: FirebaseFirestore

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        enableEdgeToEdge()
        setContentView(R.layout.activity_my_info)

        auth = FirebaseAuth.getInstance()
        db = FirebaseFirestore.getInstance()

        txtAllergy = findViewById(R.id.txtAllergy)
        txtDisease = findViewById(R.id.txtDisease)
        txtMedicine = findViewById(R.id.txtMedicine)

        txtPrescriptionMedicines = TextView(this).apply {
            text = "💊 약봉투에서 등록한 약물\n불러오는 중..."
            textSize = 16f
            setTextColor(
                android.graphics.Color.parseColor("#111111")
            )

            val margin =
                (12 * resources.displayMetrics.density).toInt()

            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            ).apply {
                topMargin = margin
            }

            isClickable = true

            setOnClickListener {
                showPrescriptionMedicineManager()
            }
        }

        (txtMedicine.parent as LinearLayout).apply {
            addView(
                txtPrescriptionMedicines,
                indexOfChild(txtMedicine) + 1
            )
        }

        txtGuardian = findViewById(R.id.txtGuardian)
        txtEmergencyContact =
            findViewById(R.id.txtEmergencyContact)

        val btnHome =
            findViewById<Button>(R.id.btnHome)

        val btnEditHealth =
            findViewById<Button>(R.id.btnEditHealth)

        val btnChangeGuardian =
            findViewById<Button>(R.id.btnChangeGuardian)

        val btnLoginInfo =
            findViewById<Button>(R.id.btnLoginInfo)

        btnHome.setOnClickListener {
            finish()
        }

        btnEditHealth.setOnClickListener {
            startActivity(
                Intent(this, EditHealthActivity::class.java)
            )
        }

        btnChangeGuardian.setOnClickListener {
            showGuardianEditDialog()
        }

        btnLoginInfo.setOnClickListener {
            val user = auth.currentUser

            if (user == null) {
                Toast.makeText(
                    this,
                    "로그인 정보가 없습니다.",
                    Toast.LENGTH_SHORT
                ).show()
            } else {
                Toast.makeText(
                    this,
                    "로그인 이메일 : ${user.email}",
                    Toast.LENGTH_SHORT
                ).show()
            }
        }
    }

    override fun onResume() {
        super.onResume()

        loadInfo()
        loadPrescriptionMedicines()
    }

    private fun loadInfo() {
        val user = auth.currentUser

        if (user == null) {
            Toast.makeText(
                this,
                "로그인 정보가 없습니다.",
                Toast.LENGTH_SHORT
            ).show()
            return
        }

        db.collection("users")
            .document(user.uid)
            .get()
            .addOnSuccessListener { document ->

                if (!document.exists()) {
                    Toast.makeText(
                        this,
                        "사용자 정보를 찾을 수 없습니다.",
                        Toast.LENGTH_SHORT
                    ).show()
                    return@addOnSuccessListener
                }

                val allergy =
                    document.getString("allergy") ?: ""

                val disease =
                    document.getString("disease") ?: ""

                val medicine =
                    document.getString("medicine") ?: ""

                val guardianName =
                    document.getString("guardianName") ?: ""

                val guardianRelation =
                    document.getString("guardianRelation") ?: ""

                val guardianPhone =
                    document.getString("guardianPhone") ?: ""

                val emergencyContactEnabled =
                    document.getBoolean(
                        "emergencyContactEnabled"
                    ) ?: false

                txtAllergy.text =
                    "알레르기 : ${
                        allergy.ifBlank {
                            "등록된 정보 없음"
                        }
                    }"

                txtDisease.text =
                    "지병 : ${
                        disease.ifBlank {
                            "등록된 정보 없음"
                        }
                    }"

                txtMedicine.text =
                    "복용 중인 약물 : ${
                        medicine.ifBlank {
                            "등록된 정보 없음"
                        }
                    }"

                txtGuardian.text =
                    if (guardianPhone.isBlank()) {
                        "등록된 보호자가 없습니다."
                    } else {
                        val nameText =
                            guardianName.ifBlank {
                                "이름 미등록"
                            }

                        val relationText =
                            guardianRelation.ifBlank {
                                "관계 미등록"
                            }

                        """
                        보호자 : $nameText ($relationText)
                        연락처 : $guardianPhone
                        """.trimIndent()
                    }

                txtEmergencyContact.text =
                    if (emergencyContactEnabled) {
                        "긴급 상황 연락 사용 중"
                    } else {
                        "긴급 상황 연락 사용 안 함"
                    }
            }
            .addOnFailureListener {
                Toast.makeText(
                    this,
                    "사용자 정보를 불러오지 못했습니다.",
                    Toast.LENGTH_SHORT
                ).show()
            }
    }

    // 약봉투에서 등록한 약물 목록
    private fun loadPrescriptionMedicines() {
        val user = auth.currentUser

        if (user == null) {
            txtPrescriptionMedicines.text =
                "처방약 : 로그인 필요"
            return
        }

        txtPrescriptionMedicines.text =
            "💊 약봉투에서 등록한 약물\n불러오는 중..."

        db.collection("users")
            .document(user.uid)
            .collection("medicineRecords")
            .get()
            .addOnSuccessListener { records ->

                val activeNames = mutableListOf<String>()
                val endedNames = mutableListOf<String>()

                for (record in records) {
                    val items =
                        record.get("medicines") as? List<*>
                            ?: continue

                    for (raw in items) {
                        val item =
                            raw as? Map<*, *> ?: continue

                        val name =
                            item["medicineName"] as? String
                                ?: continue

                        if (name.isBlank()) continue

                        val intakeStatus =
                            item["intakeStatus"] as? String
                                ?: item["status"] as? String
                                ?: "미설정"

                        when (intakeStatus) {
                            "복용 중" -> activeNames.add(name)
                            "복용 종료" -> endedNames.add(name)
                        }
                    }
                }

                val active = activeNames.distinct()

                val ended = endedNames.distinct()
                    .filterNot { it in active }

                txtPrescriptionMedicines.text = buildString {
                    append("💊 약봉투에서 등록한 약물\n\n")
                    append("복용 중 (${active.size}종)\n")

                    if (active.isEmpty()) {
                        append("등록된 약물이 없습니다.\n")
                    } else {
                        active.forEach {
                            append("• $it\n")
                        }
                    }

                    if (ended.isNotEmpty()) {
                        append("\n복용 종료 (${ended.size}종)\n")
                        ended.forEach {
                            append("• $it\n")
                        }
                    }

                    append("\n약물 목록을 눌러 복용 상태 변경")
                }
            }
            .addOnFailureListener {
                txtPrescriptionMedicines.text =
                    "처방약 : 불러오기 실패"
            }
    }

    // 약물별 복용 상태 관리
    private fun showPrescriptionMedicineManager() {
        val user = auth.currentUser ?: return

        db.collection("users")
            .document(user.uid)
            .collection("medicineRecords")
            .get()
            .addOnSuccessListener { records ->

                data class Entry(
                    val recordId: String,
                    val index: Int,
                    val name: String,
                    val status: String
                )

                val entries = mutableListOf<Entry>()

                for (record in records) {
                    val items =
                        record.get("medicines") as? List<*>
                            ?: continue

                    items.forEachIndexed { index, raw ->
                        val item =
                            raw as? Map<*, *>
                                ?: return@forEachIndexed

                        val name =
                            item["medicineName"] as? String
                                ?: return@forEachIndexed

                        val status =
                            item["intakeStatus"] as? String
                                ?: item["status"] as? String
                                ?: "미설정"

                        if (name.isNotBlank()) {
                            entries.add(
                                Entry(
                                    record.id,
                                    index,
                                    name,
                                    status
                                )
                            )
                        }
                    }
                }

                if (entries.isEmpty()) {
                    Toast.makeText(
                        this,
                        "저장된 처방약이 없습니다.",
                        Toast.LENGTH_SHORT
                    ).show()
                    return@addOnSuccessListener
                }

                val labels = entries.map {
                    "${it.name} · ${it.status}"
                }.toTypedArray()

                AlertDialog.Builder(this)
                    .setTitle("처방약 복용 상태 관리")
                    .setItems(labels) { _, selected ->

                        val entry = entries[selected]

                        val options = arrayOf(
                            "복용 중",
                            "복용 종료"
                        )

                        AlertDialog.Builder(this)
                            .setTitle(entry.name)
                            .setSingleChoiceItems(
                                options,
                                options.indexOf(entry.status)
                            ) { dialog, choice ->

                                dialog.dismiss()

                                updatePrescriptionMedicineStatus(
                                    entry.recordId,
                                    entry.index,
                                    options[choice]
                                )
                            }
                            .setNegativeButton("취소", null)
                            .show()
                    }
                    .setNegativeButton("닫기", null)
                    .show()
            }
            .addOnFailureListener {
                Toast.makeText(
                    this,
                    "처방약 목록을 불러오지 못했습니다.",
                    Toast.LENGTH_SHORT
                ).show()
            }
    }

    // 복용 상태 변경 + 알림 갱신
    private fun updatePrescriptionMedicineStatus(
        recordId: String,
        medicineIndex: Int,
        newStatus: String
    ) {
        val user = auth.currentUser ?: return

        val recordRef = db.collection("users")
            .document(user.uid)
            .collection("medicineRecords")
            .document(recordId)

        db.runTransaction { transaction ->

            val snapshot = transaction.get(recordRef)

            val rawItems =
                snapshot.get("medicines") as? List<*>
                    ?: throw IllegalStateException(
                        "약물 목록이 없습니다."
                    )

            if (medicineIndex !in rawItems.indices) {
                throw IllegalStateException(
                    "약물 위치가 변경되었습니다."
                )
            }

            val updatedItems =
                rawItems.mapIndexed { index, raw ->

                    val original =
                        raw as? Map<*, *>
                            ?: throw IllegalStateException(
                                "약물 데이터 형식이 올바르지 않습니다."
                            )

                    val item = original.entries.associate {
                        it.key.toString() to it.value
                    }.toMutableMap()

                    if (index == medicineIndex) {
                        item["intakeStatus"] = newStatus
                    }

                    item
                }

            transaction.update(
                recordRef,
                "medicines",
                updatedItems
            )

            null
        }
            .addOnSuccessListener {

                // 변경된 처방 기록을 다시 읽어 알림 갱신
                recordRef.get()
                    .addOnSuccessListener { snapshot ->

                        val updatedRecord = snapshot.data

                        if (updatedRecord != null) {

                            try {
                                MedicineAlarmScheduler.update(
                                    applicationContext,
                                    user.uid,
                                    recordId,
                                    updatedRecord
                                )

                                Toast.makeText(
                                    this,
                                    "복용 상태와 알림이 갱신되었습니다.",
                                    Toast.LENGTH_SHORT
                                ).show()

                            } catch (e: Exception) {

                                Toast.makeText(
                                    this,
                                    "복용 상태는 저장됐지만 알림 갱신에 실패했습니다: ${e.message}",
                                    Toast.LENGTH_LONG
                                ).show()
                            }

                        } else {
                            Toast.makeText(
                                this,
                                "처방 기록을 찾을 수 없습니다.",
                                Toast.LENGTH_LONG
                            ).show()
                        }

                        loadPrescriptionMedicines()
                    }
                    .addOnFailureListener {
                        Toast.makeText(
                            this,
                            "복용 상태는 저장됐지만 알림 갱신에 실패했습니다.",
                            Toast.LENGTH_LONG
                        ).show()

                        loadPrescriptionMedicines()
                    }
            }
            .addOnFailureListener { error ->
                Toast.makeText(
                    this,
                    "상태 변경 실패: ${error.message}",
                    Toast.LENGTH_LONG
                ).show()
            }
    }

    // 보호자 정보 수정
    private fun showGuardianEditDialog() {

        val user = auth.currentUser

        if (user == null) {
            Toast.makeText(
                this,
                "로그인 정보가 없습니다.",
                Toast.LENGTH_SHORT
            ).show()
            return
        }

        val container = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL

            val padding = dpToPx(22)

            setPadding(
                padding,
                dpToPx(8),
                padding,
                0
            )
        }

        val editName = EditText(this).apply {
            hint = "보호자 이름"
        }

        val editRelation = EditText(this).apply {
            hint = "관계 예: 부모님, 언니"
        }

        val editPhone = EditText(this).apply {
            hint = "보호자 전화번호"
            inputType = InputType.TYPE_CLASS_PHONE
        }

        val checkEmergency = CheckBox(this).apply {
            text = "응급 상황 시 보호자 연락 기능 사용"
        }

        container.addView(editName)
        container.addView(editRelation)
        container.addView(editPhone)
        container.addView(checkEmergency)

        // 기존 보호자 정보 불러오기
        db.collection("users")
            .document(user.uid)
            .get()
            .addOnSuccessListener { document ->

                editName.setText(
                    document.getString("guardianName") ?: ""
                )

                editRelation.setText(
                    document.getString("guardianRelation") ?: ""
                )

                editPhone.setText(
                    document.getString("guardianPhone") ?: ""
                )

                checkEmergency.isChecked =
                    document.getBoolean(
                        "emergencyContactEnabled"
                    ) ?: false
            }
            .addOnFailureListener {
                Toast.makeText(
                    this,
                    "보호자 정보를 불러오지 못했습니다.",
                    Toast.LENGTH_SHORT
                ).show()
            }

        val dialog = AlertDialog.Builder(this)
            .setTitle("보호자 정보")
            .setView(container)
            .setPositiveButton("저장", null)
            .setNegativeButton("취소", null)
            .create()

        dialog.setOnShowListener {

            dialog.getButton(
                AlertDialog.BUTTON_POSITIVE
            ).setOnClickListener {

                val name =
                    editName.text.toString().trim()

                val relation =
                    editRelation.text.toString().trim()

                val phone =
                    editPhone.text.toString()
                        .replace(" ", "")
                        .replace("-", "")
                        .trim()

                if (
                    name.isBlank() ||
                    relation.isBlank() ||
                    phone.isBlank()
                ) {
                    Toast.makeText(
                        this,
                        "보호자 정보를 모두 입력해주세요.",
                        Toast.LENGTH_SHORT
                    ).show()

                    return@setOnClickListener
                }

                if (
                    !phone.matches(
                        Regex("^01[016789][0-9]{7,8}$")
                    )
                ) {
                    Toast.makeText(
                        this,
                        "올바른 휴대전화 번호를 입력해주세요.",
                        Toast.LENGTH_SHORT
                    ).show()

                    return@setOnClickListener
                }

                val guardianData = hashMapOf<String, Any>(
                    "guardianName" to name,
                    "guardianRelation" to relation,
                    "guardianPhone" to formatPhoneNumber(phone),
                    "emergencyContactEnabled" to
                            checkEmergency.isChecked
                )

                db.collection("users")
                    .document(user.uid)
                    .update(guardianData)
                    .addOnSuccessListener {

                        Toast.makeText(
                            this,
                            "보호자 정보가 저장되었습니다.",
                            Toast.LENGTH_SHORT
                        ).show()

                        loadInfo()
                        dialog.dismiss()
                    }
                    .addOnFailureListener {
                        Toast.makeText(
                            this,
                            "보호자 정보 저장에 실패했습니다.",
                            Toast.LENGTH_SHORT
                        ).show()
                    }
            }
        }

        dialog.show()
    }

    private fun formatPhoneNumber(
        phone: String
    ): String {
        return when (phone.length) {
            10 -> {
                "${phone.substring(0, 3)}-" +
                        "${phone.substring(3, 6)}-" +
                        phone.substring(6)
            }

            11 -> {
                "${phone.substring(0, 3)}-" +
                        "${phone.substring(3, 7)}-" +
                        phone.substring(7)
            }

            else -> phone
        }
    }

    private fun dpToPx(dp: Int): Int {
        return (
                dp * resources.displayMetrics.density
                ).toInt()
    }
}
