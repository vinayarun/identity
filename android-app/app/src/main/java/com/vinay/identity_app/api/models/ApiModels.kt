package com.vinay.identity_app.api.models

import com.google.gson.annotations.SerializedName

// All timestamps are in ISO 8601 format.

data class CharacteristicsConfig(
    val id: String,
    val name: String,
    @SerializedName("possible_values") val possibleValues: List<String>,
    val description: String
)

data class Feature(
    val id: String,
    val name: String,
    val category: String,
    @SerializedName("option_a") val optionA: String,
    @SerializedName("option_b") val optionB: String,
    val description: String
)

data class RankedFeature(
    val feature: Feature,
    @SerializedName("selected_option") val selectedOption: String,
    val position: Int
)

data class Entity(
    val id: String,
    val name: String,
    val characteristics: Map<String, String>, // Assuming characteristics are key-value pairs of strings
    @SerializedName("ranked_features") val rankedFeatures: List<RankedFeature>
)

data class SimilarityScores(
    val overall: Double,
    val content: Double,
    val position: Double
)

data class SimilarEntity(
    @SerializedName("entity_summary") val entitySummary: EntitySummary, // Using a simpler EntitySummary for similar entities
    val similarity: SimilarityScores
)

// A simplified entity summary for SimilarEntity to avoid deep nesting of RankedFeatures
data class EntitySummary(
    val id: String,
    val name: String,
    val characteristics: Map<String, String> // Assuming characteristics are key-value pairs of strings
)


data class DetailedComparison(
    @SerializedName("target_entity") val targetEntity: Entity,
    @SerializedName("other_entity") val otherEntity: Entity,
    val similarity: SimilarityScores
)

// Request body for POST /entities
data class RegisterEntityRequest(
    val name: String,
    val characteristics: Map<String, String>
)

// Request body for POST /entities/{id}/features
data class SubmitFeatureAnswerRequest(
    @SerializedName("feature_id") val featureId: String,
    @SerializedName("selected_option") val selectedOption: String
)
