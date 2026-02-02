# Complete Flow Configuration Guide

## 1. Core Structure Schema
```json
{
  "flow": {},
  "trigger": {},
  "steps": [],
  "stepException": [],
  "exceptions": [],
  "subFlow": []
}
```

## 2. Detailed Component Analysis

### 2.1 Flow Object (Root Level)
```json
"flow": {
  "serviceName": String,       // Unique service identifier
  "projectName": String,       // Project grouping identifier
  "description": String,       // Optional service description
  "type": Enum,               // Service type: ["REST", "DBEVENT", "FILE", "SCHEDULER", "JMS"]
  "version": String,          // Version number (e.g., "1.0")
  "monitorEnable": Enum,      // ["YES", "NO"]
  "maskingKeys": String,      // Comma-separated sensitive fields
  "TrackingId": String        // Optional tracking identifier
}
```

#### Usage Patterns:
* Service Naming Convention: `<action><Entity>` (e.g., "getOrdersByCustomer")
* Project Naming Convention: `<domain>_<function>` (e.g., "SFDC_Contact_API")
* Monitoring Configuration:
  - Production: monitorEnable="YES" with appropriate maskingKeys
  - Development: monitorEnable="NO"

### 2.2 Trigger Configuration
```json
"trigger": {
  "trigger": Enum,           // Trigger type
  "triggerInfo": {           // Type-specific configuration
    // Varies by trigger type
  }
}
```

#### Trigger Type Specific Schemas:

##### REST Trigger
```json
"triggerInfo": {
  "type": Enum,              // HTTP Method: ["GET", "POST", "PUT", "DELETE", "PATCH"]
  "uri": String              // Endpoint path with optional parameters: "/path/{param}"
}
```

##### DBEVENT Trigger
```json
"triggerInfo": {
  "listnerDelay": String,    // Polling interval in milliseconds
  "listnerTable": String,    // Database table to monitor
  "datasourceName": String   // Database connection reference
}
```

##### FILE Trigger
```json
"triggerInfo": {
  "filePattern": String,     // File extension filter
  "listnerDelay": String,    // Polling interval
  "sourcePathDs": String,    // Source directory datasource
  "destinationPathDs": String // Target directory datasource
}
```

### 2.3 Steps Configuration
```json
"steps": [
  {
    "stepSequence": Number,   // Execution order (1-based)
    "stepName": String,       // Step identifier
    "stepAction": Enum,       // Action type
    "stepExceptionRef": String, // Exception handler reference
    "nodeInfo": {             // Action-specific configuration
      // Varies by stepAction
    }
  }
]
```

#### Step Actions and Their nodeInfo Schemas:

##### DB Action
```json
"nodeInfo": {
  "output": String,          // Output variable name
  "logic": [{
    "query": String,         // SQL query
    "queryparams": [{        // Query parameters
      "target": String,      // Parameter name
      "key": String,         // Value source
      "datatype": String     // Data type
    }],
    "method": Enum          // ["read", "write", "stored_procedure"]
  }],
  "datasourceName": String  // Database connection
}
```

##### TRANSFORM Action
```json
"nodeInfo": {
  "input": String,          // Input data reference
  "output": String,         // Output variable name
  "logic": [{
    "sourceDTType": String, // Source format
    "targetDTType": String, // Target format
    "sourceSchema": Boolean // Schema validation flag
  }]
}
```

##### APIRESPONSE Action
```json
"nodeInfo": {
  "statusCode": String,     // HTTP status code
  "contentType": String,    // Response content type
  "logic": [{
    "mappingtype": String, // Mapping type: ["CN", "GEN"]
    "key": String,        // Data source
    "target": String,     // Target field (for GEN)
    "datatype": String    // Data type (for GEN)
  }]
}
```

### 2.4 Common Patterns

#### Data Flow Patterns:
1. Input Processing:
   ```json
   "$REQUEST_PAYLOAD" → Transform → Business Logic
   ```

2. Database Operations:
   ```json
   Query → Parameters → Output → Response
   ```

3. Integration Pattern:
   ```json
   Transform → External Call → Database → File → Response
   ```

#### Error Handling Pattern:
```json
"stepException": [{
  "exceptionName": String,
  "steps": []  // Exception handling flow
}]
```

### 2.5 Best Practices

1. Naming Conventions:
   - Steps: `<action><Entity>` (e.g., "CallDB", "Transform")
   - Variables: `<stepName>O` for outputs

2. Error Handling:
   - Use stepException for recoverable errors
   - Use global exceptions for critical failures

3. Data Transformation:
   - Transform before external calls
   - Validate data at boundaries
   - Use appropriate data types

4. Security:
   - Mask sensitive data
   - Use appropriate authentication
   - Validate inputs
