# Auto-generated TypedDict definitions
from typing import TypedDict, List, Optional, Union, Any

class 17cdffeb-5b7b-494b-b6f4-7c43e620d54c(TypedDict, total=False):
    condition: dict  # Required (100%)
    displayMetadata: dict  # Required (100%)

class ActionApplier(TypedDict, total=False):
    withinDuration: dict  # Required (100%)

class ActionTypeLevelValidationV2(TypedDict, total=False):
    ordering: List[str]  # Required (100%)
    rules: dict  # Required (100%)

class ActionTypeLogic(TypedDict, total=False):
    logic: dict  # Required (100%)
    notifications: list  # Required (100%)
    revert: Union[<object>, null]  # Required (100%)
    validation: dict  # Required (100%)
    webhooks: null  # Required (100%)

class ActionTypes(TypedDict, total=False):
    actionTypeLogic: dict  # Required (100%)
    metadata: dict  # Required (100%)

class AddObjectRule(TypedDict, total=False):
    objectTypeId: str  # Required (100%)
    propertyValues: dict  # Required (100%)
    structFieldValues: dict  # Required (100%)

class Base(TypedDict, total=False):
    convertNegativeToParenthesis: null  # Required (100%)
    maximumFractionDigits: null  # Required (100%)
    maximumSignificantDigits: null  # Required (100%)
    minimumFractionDigits: null  # Required (100%)
    minimumIntegerDigits: null  # Required (100%)
    minimumSignificantDigits: null  # Required (100%)
    notation: null  # Required (100%)
    roundingMode: null  # Required (100%)
    useGrouping: bool  # Required (100%)

class BaseFormatter(TypedDict, total=False):
    timestamp: dict  # Required (100%)
    type: str  # Required (100%)

class BaseFormatter2(TypedDict, total=False):
    knownFormatter: dict  # Required (100%)
    type: str  # Required (100%)

class BaseFormatter3(TypedDict, total=False):
    number: dict  # Required (100%)
    type: str  # Required (100%)

class BaseType(TypedDict, total=False):
    type: str  # Required (100%)

class BaseType2(TypedDict, total=False):
    dimension: int  # Required (100%)
    embeddingModel: dict  # Required (100%)
    supportsSearchWith: List[str]  # Required (100%)
    type: str  # Required (100%)

class Blueprint(TypedDict, total=False):
    color: str  # Required (100%)
    locator: str  # Required (100%)

class Boolean(TypedDict, total=False):
    boolean: dict  # Required (100%)
    type: str  # Required (100%)

class BranchSettings(TypedDict, total=False):
    functionsWithExternalCallsMode: dict  # Required (100%)
    notificationsMode: dict  # Required (100%)
    webhooksMode: dict  # Required (100%)

class Cluster(TypedDict, total=False):
    configValue: Union[null, str]  # Required (100%)

class Condition(TypedDict, total=False):
    displayMetadata: null  # Required (100%)
    id: str  # Required (100%)
    left: dict  # Required (100%)
    operator: str  # Required (100%)
    right: dict  # Required (100%)
    type: str  # Required (100%)

class Configuration(TypedDict, total=False):
    defaultLayout: str  # Required (100%)
    displayAndFormat: dict  # Required (100%)
    enableLayoutUserSwitch: bool  # Required (100%)

class Configuration2(TypedDict, total=False):
    canUserModifyTimezone: bool  # Required (100%)
    defaultTimezone: dict  # Required (100%)
    timeFormat: dict  # Required (100%)

class Currency(TypedDict, total=False):
    base: dict  # Required (100%)
    currencyCode: dict  # Required (100%)
    style: str  # Required (100%)

class CustomUnit(TypedDict, total=False):
    base: dict  # Required (100%)
    unit: dict  # Required (100%)

class DataConstraints(TypedDict, total=False):
    nullability: str  # Required (100%)

class DataConstraints2(TypedDict, total=False):
    propertyTypeConstraints: List[dict]  # Required (100%)

class DataValue(TypedDict, total=False):
    stringList: dict  # Required (100%)
    type: str  # Required (100%)

class DataValue2(TypedDict, total=False):
    markingList: dict  # Required (100%)
    type: str  # Required (100%)

class Datasources(TypedDict, total=False):
    backingResourceRid: str  # Required (100%)
    datasourceRid: str  # Required (100%)
    redacted: bool  # Required (100%)
    type: str  # Required (100%)
    version: str  # Required (100%)

class Datetime(TypedDict, total=False):
    datetime: dict  # Required (100%)
    type: str  # Required (100%)

class DefaultTimezone(TypedDict, total=False):
    localTimezone: dict  # Required (100%)
    type: str  # Required (100%)

class DefaultValidation(TypedDict, total=False):
    display: dict  # Required (100%)
    validation: dict  # Required (100%)

class Definition(TypedDict, total=False):
    oneToMany: dict  # Required (100%)
    type: str  # Required (100%)

class DeleteObjectRule(TypedDict, total=False):
    objectToDelete: str  # Required (100%)

class Display(TypedDict, total=False):
    prefill: Union[<object>, null]  # Required (100%)
    renderHint: dict  # Required (100%)
    visibility: dict  # Required (100%)

class DisplayAndFormat(TypedDict, total=False):
    table: dict  # Required (100%)

class DisplayMetadata(TypedDict, total=False):
    description: Union[null, str]  # Required (100%)
    displayName: str  # Required (100%)
    visibility: str  # Required (100%)

class DisplayMetadata2(TypedDict, total=False):
    description: str  # Required (100%)
    displayName: str  # Required (100%)
    structFields: dict  # Required (100%)
    structFieldsV2: list  # Required (100%)
    typeClasses: list  # Required (100%)

class DisplayMetadata3(TypedDict, total=False):
    displayName: str  # Required (100%)
    groupDisplayName: null  # Required (100%)
    pluralDisplayName: str  # Required (100%)
    visibility: str  # Required (100%)

class DisplayMetadata4(TypedDict, total=False):
    failureMessage: str  # Required (100%)
    typeClasses: list  # Required (100%)

class DisplayMetadata5(TypedDict, total=False):
    configuration: dict  # Required (100%)
    description: str  # Required (100%)
    displayName: str  # Required (100%)
    icon: dict  # Required (100%)
    submitButtonDisplayMetadata: null  # Required (100%)
    successMessage: list  # Required (100%)
    typeClasses: list  # Required (100%)
    undoButtonConfiguration: Union[bool, null]  # Required (100%)

class DisplayMetadata6(TypedDict, total=False):
    description: Union[null, str]  # Required (100%)
    displayName: str  # Required (100%)
    groupDisplayName: null  # Required (100%)
    icon: dict  # Required (100%)
    pluralDisplayName: str  # Required (100%)
    visibility: str  # Required (100%)

class DisplayMetadata7(TypedDict, total=False):
    description: str  # Required (100%)
    displayName: str  # Required (100%)
    iconColors: dict  # Required (100%)

class DisplayOptions(TypedDict, total=False):
    displayErrors: bool  # Required (100%)

class DisplayTimezone(TypedDict, total=False):
    type: str  # Required (100%)
    user: dict  # Required (100%)

class Dropdown(TypedDict, total=False):
    shouldRemoveListQueryAfterSelection: null  # Required (100%)

class E53d1b6e-7331-4c1d-bba0-707969fb2a0a(TypedDict, total=False):
    columnName: str  # Required (100%)

class EnabledFor(TypedDict, total=False):
    actionApplier: dict  # Required (100%)
    type: str  # Required (100%)

class Entities(TypedDict, total=False):
    affectedInterfaceTypes: list  # Required (100%)
    affectedLinkTypes: list  # Required (100%)
    affectedObjectTypes: List[str]  # Required (100%)
    typeGroups: list  # Required (100%)

class EntityConfig(TypedDict, total=False):
    objectDbTypeConfigs: dict  # Required (100%)

class FailureMessage(TypedDict, total=False):
    message: str  # Required (100%)

class FormContentInOrder(TypedDict, total=False):
    parameter: dict  # Required (100%)
    type: str  # Required (100%)

class Format(TypedDict, total=False):
    stringFormat: str  # Required (100%)
    type: str  # Required (100%)

class Format2(TypedDict, total=False):
    localizedFormat: str  # Required (100%)
    type: str  # Required (100%)

class FunctionsWithExternalCallsMode(TypedDict, total=False):
    disableFunctionsWithExternalCallsOnBranches: dict  # Required (100%)
    type: str  # Required (100%)

class Geohash(TypedDict, total=False):
    geohash: dict  # Required (100%)
    type: str  # Required (100%)

class Geohash2(TypedDict, total=False):
    defaultFormat: null  # Required (100%)

class Highbury(TypedDict, total=False):
    objectDbConfigs: dict  # Required (100%)

class Icon(TypedDict, total=False):
    blueprint: dict  # Required (100%)
    type: str  # Required (100%)

class IconColors(TypedDict, total=False):
    firstColor: str  # Required (100%)
    fourthColor: str  # Required (100%)
    secondColor: str  # Required (100%)
    thirdColor: str  # Required (100%)

class InlineAction(TypedDict, total=False):
    displayOptions: dict  # Required (100%)
    parameterId: str  # Required (100%)
    rid: str  # Required (100%)

class KnownFormatter(TypedDict, total=False):
    type: str  # Required (100%)
    userId: dict  # Required (100%)

class Left(TypedDict, total=False):
    propertyType: dict  # Required (100%)
    type: str  # Required (100%)

class ListLengthValidation(TypedDict, total=False):
    maxLength: Union[int, null]  # Required (100%)
    minLength: int  # Required (100%)

class Logic(TypedDict, total=False):
    actionLogRule: null  # Required (100%)
    rules: List[dict]  # Required (100%)

class ManyToOneLinkMetadata(TypedDict, total=False):
    apiName: str  # Required (100%)
    displayMetadata: dict  # Required (100%)
    typeClasses: Union[List[<object>], list]  # Required (100%)

class Mapping(TypedDict, total=False):
    approved_by: str  # Required (100%)
    created_by: str  # Required (100%)
    created_timestamp: str  # Required (100%)
    last_modified_by: str  # Required (100%)
    last_modified_timestamp: str  # Required (100%)
    logic: str  # Required (100%)
    logic_keywords: str  # Required (100%)
    rule_description: str  # Required (100%)
    rule_id: str  # Required (100%)
    rule_name: str  # Required (100%)

class Marketplace(TypedDict, total=False):
    installationRid: str  # Required (100%)

class MarkingList(TypedDict, total=False):
    markings: List[str]  # Required (100%)

class Metadata(TypedDict, total=False):
    actionApplyClientSettings: null  # Required (100%)
    actionLogConfiguration: null  # Required (100%)
    apiName: str  # Required (100%)
    branchSettings: dict  # Required (100%)
    displayMetadata: dict  # Required (100%)
    entities: dict  # Required (100%)
    formContentInOrder: List[dict]  # Required (100%)
    notificationSettings: dict  # Required (100%)
    parameterOrdering: List[str]  # Required (100%)
    provenance: null  # Required (100%)
    rid: str  # Required (100%)
    stagingMediaSetRid: null  # Required (100%)
    status: dict  # Required (100%)
    submissionConfiguration: null  # Required (100%)
    version: str  # Required (100%)

class MigrationStatus(TypedDict, total=False):
    migrationNotAttempted: dict  # Required (100%)
    type: str  # Required (100%)

class Minimum(TypedDict, total=False):
    inclusive: bool  # Required (100%)
    value: dict  # Required (100%)

class ModifyObjectRule(TypedDict, total=False):
    objectToModify: str  # Required (100%)
    propertyValues: dict  # Required (100%)
    structFieldValues: dict  # Required (100%)

class NotificationSettings(TypedDict, total=False):
    redactionOverride: null  # Required (100%)
    renderingSettings: dict  # Required (100%)

class NotificationsMode(TypedDict, total=False):
    disableNotificationsOnBranches: dict  # Required (100%)
    type: str  # Required (100%)

class Number(TypedDict, total=False):
    customUnit: dict  # Required (100%)
    type: str  # Required (100%)

class Number2(TypedDict, total=False):
    currency: dict  # Required (100%)
    type: str  # Required (100%)

class ObjectDbConfigs(TypedDict, total=False):
    ri.highbury.main.cluster.1: dict  # Required (100%)

class ObjectDbTypeConfigs(TypedDict, total=False):
    highbury: dict  # Required (100%)

class ObjectParameterPropertyValue(TypedDict, total=False):
    parameterId: str  # Required (100%)
    propertyTypeId: str  # Required (100%)

class ObjectQuery(TypedDict, total=False):
    objectQuery: dict  # Required (100%)
    type: str  # Required (100%)

class ObjectQuery2(TypedDict, total=False):
    objectSet: null  # Required (100%)

class ObjectReference(TypedDict, total=False):
    maybeCreateObjectOption: null  # Required (100%)
    objectTypeId: str  # Required (100%)

class ObjectReferenceList(TypedDict, total=False):
    objectTypeId: str  # Required (100%)

class ObjectStorageV2(TypedDict, total=False):
    editsHistoryImportConfiguration: null  # Required (100%)
    migrationConfiguration: null  # Required (100%)

class ObjectTypes(TypedDict, total=False):
    actionLogsRequired: bool  # Required (100%)
    aliases: list  # Required (100%)
    apiName: str  # Required (100%)
    arePatchesEnabled: bool  # Required (100%)
    copyEditsWhenIndexingOnBranch: bool  # Required (100%)
    datasources: List[dict]  # Required (100%)
    displayMetadata: dict  # Required (100%)
    editsResolutionStrategies: dict  # Required (100%)
    entityConfig: dict  # Required (100%)
    id: str  # Required (100%)
    interfaces: list  # Required (100%)
    isHighScaleIndexingEnabled: bool  # Required (100%)
    migrationStatus: dict  # Required (100%)
    onlyAllowPrivilegedEdits: bool  # Required (100%)
    primaryKeys: List[str]  # Required (100%)
    properties: List[dict]  # Required (100%)
    propertyValuePointerDatasourceMapping: dict  # Required (100%)
    redacted: null  # Required (100%)
    rid: str  # Required (100%)
    stagedSchemaMigrations: dict  # Required (100%)
    status: dict  # Required (100%)
    targetStorageBackend: dict  # Required (100%)
    titlePropertyId: str  # Required (100%)
    trackEditHistory: bool  # Required (100%)
    traits: dict  # Required (100%)
    typeGroups: Union[List[str], list]  # Required (100%)
    provenance: Optional[dict]  # Optional (10%)

class OneOf(TypedDict, total=False):
    useIgnoreCase: bool  # Required (100%)
    values: List[str]  # Required (100%)

class OneSidePrimaryKeyToManySidePropertyMapping(TypedDict, total=False):
    ri.ontology.main.property.8b920d22-30da-4064-bcb2-2e6eaac8198d: str  # Required (100%)

class OneSidePrimaryKeyToManySidePropertyMapping2(TypedDict, total=False):
    ri.ontology.main.property.2c094230-07e4-40df-a709-6945d3f3443c: str  # Required (100%)

class OneSidePrimaryKeyToManySidePropertyMapping3(TypedDict, total=False):
    ri.ontology.main.property.a759a3e2-2d7a-4781-b525-c46a3bd4a323: str  # Required (100%)

class OneSidePrimaryKeyToManySidePropertyMapping4(TypedDict, total=False):
    ri.ontology.main.property.c46a5331-c9b1-42d8-88be-536ff085eefe: str  # Required (100%)

class OneSidePrimaryKeyToManySidePropertyMapping5(TypedDict, total=False):
    ri.ontology.main.property.893418ee-32ed-4498-b192-4eb9b625a8e6: str  # Required (100%)

class OneSidePrimaryKeyToManySidePropertyMapping6(TypedDict, total=False):
    ri.ontology.main.property.55c34e4a-84fd-46b0-9e35-df854931d077: str  # Required (100%)

class OneSidePrimaryKeyToManySidePropertyMapping7(TypedDict, total=False):
    ri.ontology.main.property.79c86971-67d2-4755-ba55-0fab512c61bf: str  # Required (100%)

class OneSidePrimaryKeyToManySidePropertyMapping8(TypedDict, total=False):
    ri.ontology.main.property.fac04582-5fec-4a4a-b731-1d94b98fffa5: str  # Required (100%)

class OneToMany(TypedDict, total=False):
    cardinalityHint: str  # Required (100%)
    manySideForeignKeyPropertyId: str  # Required (100%)
    manyToOneLinkMetadata: dict  # Required (100%)
    objectTypeIdManySide: str  # Required (100%)
    objectTypeIdOneSide: str  # Required (100%)
    objectTypeRidManySide: str  # Required (100%)
    objectTypeRidOneSide: str  # Required (100%)
    oneSidePrimaryKeyToManySidePropertyMapping: dict  # Required (100%)
    oneToManyLinkMetadata: dict  # Required (100%)

class Parameter(TypedDict, total=False):
    displayMetadata: dict  # Required (100%)
    id: str  # Required (100%)
    rid: str  # Required (100%)
    type: dict  # Required (100%)
    validation: dict  # Required (100%)

class Prefill(TypedDict, total=False):
    objectParameterPropertyValue: dict  # Required (100%)
    type: str  # Required (100%)

class PrimaryKeyMapping(TypedDict, total=False):
    ri.foundry.main.dataset.e53d1b6e-7331-4c1d-bba0-707969fb2a0a: dict  # Required (100%)

class PrimaryKeyMapping10(TypedDict, total=False):
    ri.foundry.main.dataset.0714e987-2362-4f90-9e10-6da377e45038: dict  # Required (100%)

class PrimaryKeyMapping2(TypedDict, total=False):
    ri.foundry.main.dataset.8b618b97-f40a-4b29-89f6-564c3fb99231: dict  # Required (100%)

class PrimaryKeyMapping3(TypedDict, total=False):
    ri.foundry.main.dataset.89bf4d89-8b38-44c9-9403-2bf6a2d33e9e: dict  # Required (100%)

class PrimaryKeyMapping4(TypedDict, total=False):
    ri.foundry.main.dataset.5c389e56-b889-4bb1-8482-542040550084: dict  # Required (100%)

class PrimaryKeyMapping5(TypedDict, total=False):
    ri.foundry.main.dataset.65779fe1-889d-4662-8aab-f952d2855749: dict  # Required (100%)

class PrimaryKeyMapping6(TypedDict, total=False):
    ri.foundry.main.dataset.5f4d08c6-d111-43f9-824e-873d792cee04: dict  # Required (100%)

class PrimaryKeyMapping7(TypedDict, total=False):
    ri.foundry.main.dataset.99373bba-308f-4ef0-99d8-fb35df707e58: dict  # Required (100%)

class PrimaryKeyMapping8(TypedDict, total=False):
    ri.foundry.main.dataset.10e87b2a-3035-428f-b82b-8841edeedd1c: dict  # Required (100%)

class PrimaryKeyMapping9(TypedDict, total=False):
    ri.foundry.main.dataset.5117fbee-6532-423e-a786-1786118bd851: dict  # Required (100%)

class Properties(TypedDict, total=False):
    apiName: str  # Required (100%)
    baseFormatter: Union[<object>, null]  # Required (100%)
    baseType: dict  # Required (100%)
    displayMetadata: dict  # Required (100%)
    id: str  # Required (100%)
    indexedForSearch: bool  # Required (100%)
    inlineAction: Union[<object>, null]  # Required (100%)
    primaryKeyMapping: dict  # Required (100%)
    renderHints: Union[List[str], list]  # Required (100%)
    rid: str  # Required (100%)
    ruleSetBinding: Union[<object>, null]  # Required (100%)
    searchCapabilities: dict  # Required (100%)
    sharedPropertyTypeApiName: null  # Required (100%)
    sharedPropertyTypeRid: null  # Required (100%)
    source: dict  # Required (100%)
    status: dict  # Required (100%)
    type: str  # Required (100%)
    typeClasses: list  # Required (100%)
    dataConstraints: Optional[dict]  # Optional (1%)
    valueType: Optional[dict]  # Optional (1%)

class PropertyTypeConstraints(TypedDict, total=False):
    constraints: dict  # Required (100%)
    failureMessage: dict  # Required (100%)

class PropertyValuePointerDatasourceMapping(TypedDict, total=False):
    timeSeriesConfig: dict  # Required (100%)

class PropertyValues(TypedDict, total=False):
    description: dict  # Required (100%)
    long_description: dict  # Required (100%)

class PropertyValues2(TypedDict, total=False):
    confidence: dict  # Required (100%)
    entity_id: dict  # Required (100%)
    entity_type: dict  # Required (100%)
    full_analysis: dict  # Required (100%)
    status: dict  # Required (100%)
    title: dict  # Required (100%)
    total_value: dict  # Required (100%)

class PropertyValues3(TypedDict, total=False):
    employment_type: dict  # Required (100%)
    industry_expertise: dict  # Required (100%)
    is_palantir_alumnus: dict  # Required (100%)
    name: dict  # Required (100%)
    personal_email: dict  # Required (100%)
    primary_location: dict  # Required (100%)

class PropertyValues4(TypedDict, total=False):
    cost: dict  # Required (100%)
    part_id: dict  # Required (100%)
    supplier_id: dict  # Required (100%)
    title: dict  # Required (100%)

class PropertyValues5(TypedDict, total=False):
    country_id: dict  # Required (100%)
    date_ended: dict  # Required (100%)
    date_started: dict  # Required (100%)
    tariff_percentage: dict  # Required (100%)
    title: dict  # Required (100%)

class PropertyValues6(TypedDict, total=False):
    action: dict  # Required (100%)
    analysis_id: dict  # Required (100%)
    confidence: dict  # Required (100%)
    current_value: dict  # Required (100%)
    decided_at: dict  # Required (100%)
    decided_by: dict  # Required (100%)
    recommendation_id: dict  # Required (100%)
    recommended_value: dict  # Required (100%)
    status: dict  # Required (100%)
    target_field: dict  # Required (100%)
    title: dict  # Required (100%)
    value: dict  # Required (100%)

class PropertyValues7(TypedDict, total=False):
    cv_id: dict  # Required (100%)
    id: dict  # Required (100%)
    linked_profile_id: dict  # Required (100%)
    title: dict  # Required (100%)

class PropertyValues8(TypedDict, total=False):
    company_id: dict  # Required (100%)
    confidence: dict  # Required (100%)
    extracted_timestamp: dict  # Required (100%)
    insight_content: dict  # Required (100%)
    insight_id: dict  # Required (100%)
    insight_title: dict  # Required (100%)
    insight_type: dict  # Required (100%)
    reasoning: dict  # Required (100%)
    source_chunk_id: dict  # Required (100%)
    source_document_type: dict  # Required (100%)
    source_timestamp: dict  # Required (100%)

class Provenance(TypedDict, total=False):
    source: dict  # Required (100%)

class Range(TypedDict, total=False):
    range: dict  # Required (100%)
    type: str  # Required (100%)

class Range2(TypedDict, total=False):
    maximum: null  # Required (100%)
    minimum: Union[<object>, null]  # Required (100%)

class RecommendationId(TypedDict, total=False):
    type: str  # Required (100%)
    uniqueIdentifier: dict  # Required (100%)

class Reference(TypedDict, total=False):
    traitId: str  # Required (100%)
    version: str  # Required (100%)

class Relations(TypedDict, total=False):
    arePatchesEnabled: bool  # Required (100%)
    definition: dict  # Required (100%)
    description: null  # Required (100%)
    entityConfig: dict  # Required (100%)
    id: str  # Required (100%)
    migrationStatus: dict  # Required (100%)
    redacted: null  # Required (100%)
    rid: str  # Required (100%)
    status: dict  # Required (100%)
    targetStorageBackend: dict  # Required (100%)

class RenderHint(TypedDict, total=False):
    textInput: dict  # Required (100%)
    type: str  # Required (100%)

class RenderHint2(TypedDict, total=False):
    dropdown: dict  # Required (100%)
    type: str  # Required (100%)

class RenderHint3(TypedDict, total=False):
    numericInput: dict  # Required (100%)
    type: str  # Required (100%)

class RenderHint4(TypedDict, total=False):
    dateTimePicker: dict  # Required (100%)
    type: str  # Required (100%)

class RenderHint5(TypedDict, total=False):
    textArea: dict  # Required (100%)
    type: str  # Required (100%)

class RenderingSettings(TypedDict, total=False):
    allNotificationRenderingMustSucceed: dict  # Required (100%)
    type: str  # Required (100%)

class Required(TypedDict, total=False):
    required: dict  # Required (100%)
    type: str  # Required (100%)

class Required2(TypedDict, total=False):
    notRequired: dict  # Required (100%)
    type: str  # Required (100%)

class Required3(TypedDict, total=False):
    listLengthValidation: dict  # Required (100%)
    type: str  # Required (100%)

class Revert(TypedDict, total=False):
    enabledFor: List[dict]  # Required (100%)

class Right(TypedDict, total=False):
    dataValue: dict  # Required (100%)
    type: str  # Required (100%)

class Root(TypedDict, total=False):
    actionTypes: List[dict]  # Required (100%)
    interfaces: list  # Required (100%)
    objectTypes: List[dict]  # Required (100%)
    relations: List[dict]  # Required (100%)
    sharedProperties: List[dict]  # Required (100%)
    typeGroups: List[dict]  # Required (100%)
    version: int  # Required (100%)

class RuleSetBinding(TypedDict, total=False):
    bindings: dict  # Required (100%)
    ruleSetRid: str  # Required (100%)

class Rules(TypedDict, total=False):
    modifyObjectRule: dict  # Required (100%)
    type: str  # Required (100%)

class Rules10(TypedDict, total=False):
    ri.actions.main.validation-rule.4a0ca7d7-bff5-4e1f-b1a3-061e7c1ee861: dict  # Required (100%)

class Rules11(TypedDict, total=False):
    ri.actions.main.validation-rule.9d37d21c-8899-4fc2-ac17-afd223ce2162: dict  # Required (100%)

class Rules12(TypedDict, total=False):
    ri.actions.main.validation-rule.f4b70812-4185-4214-9770-8c33dbc9ff9c: dict  # Required (100%)

class Rules13(TypedDict, total=False):
    ri.actions.main.validation-rule.effe027b-9191-494a-8be7-a500f5561120: dict  # Required (100%)

class Rules2(TypedDict, total=False):
    addObjectRule: dict  # Required (100%)
    type: str  # Required (100%)

class Rules3(TypedDict, total=False):
    deleteObjectRule: dict  # Required (100%)
    type: str  # Required (100%)

class Rules4(TypedDict, total=False):
    ri.actions.main.validation-rule.17cdffeb-5b7b-494b-b6f4-7c43e620d54c: dict  # Required (100%)

class Rules5(TypedDict, total=False):
    ri.actions.main.validation-rule.02b92e24-79ce-4601-ae71-35984819d6e7: dict  # Required (100%)

class Rules6(TypedDict, total=False):
    ri.actions.main.validation-rule.79d4093b-2f42-4183-ad4a-15a6f368984d: dict  # Required (100%)

class Rules7(TypedDict, total=False):
    ri.actions.main.validation-rule.3a46243e-2c77-4caa-8fd4-1f9fbb6b58a0: dict  # Required (100%)

class Rules8(TypedDict, total=False):
    ri.actions.main.validation-rule.1fdef66a-17fb-4f94-843c-1790ff0a9d1c: dict  # Required (100%)

class Rules9(TypedDict, total=False):
    ri.actions.main.validation-rule.a89403c2-d813-4d5a-aab1-9be9227ba752: dict  # Required (100%)

class SearchCapabilities(TypedDict, total=False):
    fullTextRegex: bool  # Required (100%)
    wildcardOptimized: bool  # Required (100%)

class SharedProperties(TypedDict, total=False):
    aliases: list  # Required (100%)
    apiName: str  # Required (100%)
    baseFormatter: null  # Required (100%)
    baseType: dict  # Required (100%)
    displayMetadata: dict  # Required (100%)
    gothamMapping: null  # Required (100%)
    indexedForSearch: bool  # Required (100%)
    provenance: null  # Required (100%)
    renderHints: List[str]  # Required (100%)
    rid: str  # Required (100%)
    searchCapabilities: dict  # Required (100%)
    type: dict  # Required (100%)
    typeClasses: list  # Required (100%)
    dataConstraints: Optional[dict]  # Optional (33%)

class Source(TypedDict, total=False):
    columnName: str  # Required (100%)
    datasourceBackingResourceRid: str  # Required (100%)
    type: str  # Required (100%)

class Source2(TypedDict, total=False):
    datasourceBackingResourceRid: str  # Required (100%)
    type: str  # Required (100%)

class Source3(TypedDict, total=False):
    marketplace: dict  # Required (100%)
    type: str  # Required (100%)

class StagedSchemaMigrations(TypedDict, total=False):
    migrations: dict  # Required (100%)

class Status(TypedDict, total=False):
    experimental: dict  # Required (100%)
    type: str  # Required (100%)

class String(TypedDict, total=False):
    analyzerOverride: null  # Required (100%)
    enableAsciiFolding: null  # Required (100%)
    isLongText: bool  # Required (100%)
    supportsEfficientLeadingWildcard: null  # Required (100%)
    supportsExactMatching: bool  # Required (100%)
    supportsFullTextRegex: null  # Required (100%)

class String2(TypedDict, total=False):
    oneOf: dict  # Required (100%)
    type: str  # Required (100%)

class StringList(TypedDict, total=False):
    strings: List[str]  # Required (100%)

class Table(TypedDict, total=False):
    columnWidthByParameterRid: dict  # Required (100%)
    enableFileImport: bool  # Required (100%)
    fitHorizontally: bool  # Required (100%)
    frozenColumnCount: int  # Required (100%)
    rowHeightInLines: int  # Required (100%)

class TargetStorageBackend(TypedDict, total=False):
    objectStorageV2: dict  # Required (100%)
    type: str  # Required (100%)

class Taurus rule(TypedDict, total=False):
    mapping: dict  # Required (100%)
    reference: dict  # Required (100%)

class Taurus rule2(TypedDict, total=False):
    2.0.0: dict  # Required (100%)

class Text(TypedDict, total=False):
    text: dict  # Required (100%)
    type: str  # Required (100%)

class Text2(TypedDict, total=False):
    maxLength: null  # Required (100%)
    minLength: null  # Required (100%)
    regex: null  # Required (100%)

class Text3(TypedDict, total=False):
    lms: str  # Required (100%)
    type: str  # Required (100%)

class TimeFormat(TypedDict, total=False):
    timeFormat12Hour: dict  # Required (100%)
    type: str  # Required (100%)

class Timestamp(TypedDict, total=False):
    displayTimezone: dict  # Required (100%)
    format: dict  # Required (100%)

class Timestamp2(TypedDict, total=False):
    configuration: dict  # Required (100%)

class Title(TypedDict, total=False):
    parameterId: str  # Required (100%)
    type: str  # Required (100%)

class Traits(TypedDict, total=False):
    actionLogMetadata: null  # Required (100%)
    sensorTrait: null  # Required (100%)
    workflowObjectTypeTraits: dict  # Required (100%)

class Type(TypedDict, total=False):
    string: dict  # Required (100%)
    type: str  # Required (100%)

class Type2(TypedDict, total=False):
    objectReference: dict  # Required (100%)
    type: str  # Required (100%)

class Type3(TypedDict, total=False):
    double: Union[<object>, int]  # Required (100%)
    type: str  # Required (100%)

class Type4(TypedDict, total=False):
    date: dict  # Required (100%)
    type: str  # Required (100%)

class Type5(TypedDict, total=False):
    objectReferenceList: dict  # Required (100%)
    type: str  # Required (100%)

class TypeClasses(TypedDict, total=False):
    kind: str  # Required (100%)
    name: str  # Required (100%)

class TypeGroups(TypedDict, total=False):
    displayMetadata: dict  # Required (100%)
    rid: str  # Required (100%)

class UniqueIdentifier(TypedDict, total=False):
    linkId: str  # Required (100%)

class Unit(TypedDict, total=False):
    constant: str  # Required (100%)
    type: str  # Required (100%)

class Validation(TypedDict, total=False):
    allowedValues: dict  # Required (100%)
    required: dict  # Required (100%)

class Validation2(TypedDict, total=False):
    conditionalOverrides: list  # Required (100%)
    defaultValidation: dict  # Required (100%)
    structFieldValidations: dict  # Required (100%)

class Validation3(TypedDict, total=False):
    actionTypeLevelValidationV2: dict  # Required (100%)

class Value(TypedDict, total=False):
    staticValue: dict  # Required (100%)
    type: str  # Required (100%)

class ValueType(TypedDict, total=False):
    rid: str  # Required (100%)
    versionId: str  # Required (100%)

class Visibility(TypedDict, total=False):
    editable: dict  # Required (100%)
    type: str  # Required (100%)

class WebhooksMode(TypedDict, total=False):
    disableWebhooksOnBranches: dict  # Required (100%)
    type: str  # Required (100%)

class WithinDuration(TypedDict, total=False):
    unit: str  # Required (100%)
    value: int  # Required (100%)

class WorkflowObjectTypeTraits(TypedDict, total=False):
    Taurus rule: dict  # Required (100%)


# Pattern Statistics:
# Total patterns: 188
# Merge threshold: 0.8
# Optional threshold: 0.8
# - Status: 109 occurrences, 2 fields
# - BaseType: 94 occurrences, 1 fields
# - DisplayMetadata: 85 occurrences, 3 fields
# - SearchCapabilities: 85 occurrences, 2 fields
# - Properties: 79 occurrences, 20 fields
# - Text: 67 occurrences, 2 fields
# - Source: 63 occurrences, 3 fields
# - DefaultValidation: 54 occurrences, 2 fields
# - Display: 54 occurrences, 3 fields
# - DisplayMetadata2: 54 occurrences, 5 fields