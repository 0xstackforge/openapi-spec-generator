# Flow Configuration Documentation

## Core Structure Overview
* Root level contains 5 main sections:
  - flow
  - trigger 
  - steps
  - stepException
  - exceptions
  - subFlow

## 1. Flow Object (Root > flow)
* Contains core service configuration
* Required for all flow definitions

### Attributes:
* `serviceName` (String)
  - Unique identifier for the service
  - Example: "getOrdersByCustomer", "UPDATE_contact"
  
* `projectName` (String)
  - Parent project identifier
  - Example: "SampleJson", "SFDC_Contact_API"

* `description` (String)
  - Optional service description
  - Can be empty

* `type` (String)
  - Service type identifier
  - Valid values: ["REST", "DBEVENT", "FILE", "SCHEDULER", "JMS"]

* `version` (String)
  - Service version number
  - Format: "1.0", "2.0" etc.

* `monitorEnable` (String)
  - Enables transaction monitoring
  - Values: 
    - "YES": Full monitoring enabled
    - "NO": Monitoring disabled
  - Controls logging of:
    - Transaction start/end times
    - Step inputs/outputs
    - Exceptions

* `maskingKeys` (String)
  - Comma-separated list of fields to mask in monitoring
  - Example: "password,ssn,creditCard"
  - Only applicable when monitorEnable="YES"

* `TrackingId` (String)
  - Optional identifier for transaction tracking
  - Used with monitoring features

## 2. Trigger Object (Root > trigger)
* Defines how the service is initiated
* Only one trigger allowed per flow

### Attributes:
* `trigger` (String)
  - Type of trigger mechanism
  - Valid values: ["REST", "DBEVENT", "FILE", "SCHEDULER", "JMS"]

* `triggerInfo` (Object)
  - Configuration specific to trigger type
  - Structure varies by trigger type

### Trigger Type Specific Configurations:

#### REST Trigger
```json
{
  "type": "GET|POST|PUT|DELETE|PATCH",
  "uri": "/path/{pathParam}"
}
```

#### DBEVENT Trigger
```json
{
  "listnerDelay": "1000",
  "listnerTable": "tableName",
  "datasource-name": "dataSourceId"
}
```

#### FILE Trigger
```json
{
  "filePattern": "*.json|*.csv|*.txt",
  "listnerDelay": "1000",
  "sourcePathDs": "sourceDataSource",
  "destinationPathDs": "destDataSource"
}
```

#### SCHEDULER Trigger
```json
{
  "scheduleDelay": "1000",
  "initialDelay": "5000"
}
```

#### JMS Trigger
```json
{
  "listnerDelay": "1000",
  "queueName": "queueId",
  "datasource-name": "jmsDataSource"
}
```

## 3. Steps Array (Root > steps)
* Ordered array of execution steps
* Each step represents an atomic operation

### Common Step Attributes:
* `stepSequence` (Number)
  - Execution order identifier
  - Must be unique within flow
  - Ascending order execution

* `stepName` (String)
  - Unique identifier for step
  - Used in logging and references

* `stepAction` (String)
  - Type of operation
  - Valid values: ["DB", "APIRESPONSE", "TRANSFORM", "REST", "OUTPUT", "FILE", "DECISIONBOX", "UTILITY", "JMS", "MAIL"]

* `stepExceptionRef` (String)
  - Reference to exception handler
  - Maps to stepException definitions

* `nodeInfo` (Object)
  - Step specific configuration
  - Structure varies by stepAction

### Step Action Specific Configurations:

#### DB Action
```json
{
  "output": "outputVar",
  "logic": [{
    "query": "SQL_QUERY",
    "queryparams": [{
      "target": "paramName",
      "key": "valueSource",
      "datatype": "string|number|object|double"
    }],
    "method": "read|write|stored_procedure"
  }],
  "datasourceName": "dbSource"
}
```

#### APIRESPONSE Action
```json
{
  "statusCode": "200|400|500",
  "contentType": "application/json",
  "logic": [{
    "mappingtype": "CN|GEN",
    "key": "sourceData",
    "target": "targetField",
    "datatype": "string|number|boolean|json"
  }]
}
```

[Continue with other step actions...]

## 4. Step Exception Array (Root > stepException)
* Exception handlers for specific steps
* Multiple handlers allowed
* Referenced by stepExceptionRef

## 5. Global Exceptions (Root > exceptions)
* Flow-level exception handling
* Single handler per flow
* Catches unhandled exceptions

## 6. SubFlow Array (Root > subFlow)
* Reusable flow components
* Referenced by other steps
* Contains own step definitions

### SubFlow Structure
```json
{
  "stepName": "subFlowName",
  "stepAction": "SUBFLOW",
  "input": "inputVar",
  "output": "outputVar",
  "steps": []
}
```

## Common Patterns & Best Practices

### Error Handling
* Use stepException for step-specific errors
* Implement global exception handler
* Include appropriate status codes
* Log meaningful error messages

### Data Flow
* Use consistent naming for output variables
* Chain steps using pipeline variables
* Transform data between incompatible steps
* Validate data at service boundaries

### Security
* Implement appropriate authentication
* Use maskingKeys for sensitive data
* Validate input parameters
* Secure database connections

### Monitoring
* Enable monitoring for production flows
* Configure appropriate logging levels
* Mask sensitive information
* Include tracking IDs for correlation
