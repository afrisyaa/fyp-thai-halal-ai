<?php

// Thai form error messages. Rules that are not listed here fall back to English.
return [
    'required' => 'กรุณากรอก:attribute',
    'string' => ':attributeต้องเป็นข้อความ',
    'email' => ':attributeต้องเป็นอีเมลที่ถูกต้อง',
    'unique' => ':attributeนี้ถูกใช้งานแล้ว',
    'confirmed' => 'การยืนยัน:attributeไม่ตรงกัน',
    'in' => ':attributeที่เลือกไม่ถูกต้อง',
    'image' => ':attributeต้องเป็นไฟล์รูปภาพ',
    'uploaded' => 'อัปโหลด:attributeไม่สำเร็จ',
    'max' => [
        'string' => ':attributeต้องไม่เกิน :max ตัวอักษร',
        'file' => ':attributeต้องมีขนาดไม่เกิน :max กิโลไบต์',
    ],
    'min' => [
        'string' => ':attributeต้องมีอย่างน้อย :min ตัวอักษร',
    ],

    'attributes' => [
        'first_name' => 'ชื่อ',
        'last_name' => 'นามสกุล',
        'email' => 'อีเมล',
        'phone_number' => 'หมายเลขโทรศัพท์',
        'position' => 'ตำแหน่ง',
        'password' => 'รหัสผ่าน',
        'company_name' => 'ชื่อบริษัท',
        'company_address' => 'ที่อยู่บริษัท',
        'business_reg' => 'เลขทะเบียนธุรกิจ',
        'status' => 'บทบาท',
        'product_name' => 'ชื่อสินค้า',
        'ingredient_image' => 'รูปฉลากส่วนประกอบ',
        'comment' => 'หมายเหตุ',
    ],
];
