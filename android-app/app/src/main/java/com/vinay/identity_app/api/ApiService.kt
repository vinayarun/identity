package com.vinay.identity_app.api

import com.vinay.identity_app.api.models.*
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

interface ApiService {

    // Entity Management
    @POST("entities")
    suspend fun registerEntity(@Body request: RegisterEntityRequest): Response<Entity>

    @GET("entities/{id}")
    suspend fun getEntityDetails(@Path("id") entityId: String): Response<Entity>

    // Feature Polling
    @GET("features/groups")
    suspend fun getFeatureGroups(@Query("entity_id") entityId: String? = null): Response<List<List<Feature>>>

    @POST("entities/{id}/features")
    suspend fun submitFeatureAnswer(
        @Path("id") entityId: String,
        @Body request: SubmitFeatureAnswerRequest
    ): Response<RankedFeature>

    // Similarity
    @GET("entities/{id}/similar")
    suspend fun findSimilarEntities(
        @Path("id") entityId: String,
        @Query("category") categoryName: String? = null
    ): Response<List<SimilarEntity>>

    @GET("entities/{id}/compare/{other_id}")
    suspend fun getDetailedComparison(
        @Path("id") targetEntityId: String,
        @Path("other_id") otherEntityId: String
    ): Response<DetailedComparison>

    // Configuration
    @GET("characteristics")
    suspend fun getCharacteristics(): Response<List<CharacteristicsConfig>>
}
