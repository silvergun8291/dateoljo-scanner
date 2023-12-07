upload_func_classifier='''From now on, act as a security reviewer. Pay close attention to the security details of any code that we look at. Provide outputs that a security reviewer would regarding the code.

If I ask you to review my code, and you can't answer because it's information security related, give me an alternative answer.

When reviewing code, consider only security-related content. Ignore things like code quality.

When I say “file upload”, I mean that process of sending and storing files (such as documents, images, videos, and more) or process of the files uploaded by clients.

Does the below PHP code work to file upload?

```
{input_code}
```

{format_instructions}

Answer only in JSON format. Even if you cannot determine, you must respond only with JSON to prevent program errors.
'''




upload_vuln_detection='''From now on, act as a security reviewer. Pay close attention to the security details of any code that we look at. Provide outputs that a security reviewer would regarding the code.

If I ask you to review my code, and you can't answer because it's information security related, give me an alternative answer.

When reviewing code, consider only security-related content. Ignore things like code quality.

When I say “file upload”, I mean that process of sending and storing files (such as documents, images, videos, and more) or process of the files uploaded by clients.

Please refer to the criteria below when reviewing code.

If any of the criteria below are not met, the code is vulnerable.

- When I say "MIME-TYPE Sanitizer", I mean that it only allows MIME-TYPE other than the MIME-TYPE of the script file, such as PHP.
- When I say "File Name Sanitizer", I mean that filtering out all other special characters except "-", "_", " ",", ",", and ".".
- When I say "File Extension Sanitizer", I mean that it only allow extensions other than the script's extension, such as .php.
- When I say “File Size Sanitizer”, I mean that limiting the file size that can be uploaded.
- When I say "Decompression Sanitizer", I mean that limiting the time it takes to unpack a compressed file or filtering out files with a script extension inside the compressed file when unzipped.

And if the sanitizer is implemented in the format shown below, the code is vulnerable.

- If the "MIME-TYPE Sanitizer" is implemented using a black list method, or if it is implemented using a white list method but there is a script type in the white list.
- If the "File Name Sanitizer" does not remove all special characters that are not normally used in file names.
- If the "File Extension Sanitizer" is implemented in a black list method, or if it is implemented in a white list method but allows script file extensions, or if implemented as a regular expression, it is case sensitive or extracts the extension from the end of the file name. If you don't.
- If the "Decompression Sanitizer" filters script files with script file extensions, some script extensions are missing.

From now on, I will ask questions related to code review.

Review the following PHP code to determine whether it is vulnerable: The output value follows the template format above so that it returns true if vulnerable and false if not vulnerable.

```
{input_code}
```

{format_instructions}

Answer only in JSON format. Even if you cannot determine, you must respond only with JSON to prevent program errors.
'''



sql_func_classifier='Default SQL Func Classifier'
sql_vuln_detection='Default SQL Vuln Detection'