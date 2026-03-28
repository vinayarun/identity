package com.vinay.identity_app.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.vinay.identity_app.api.ApiService
import com.vinay.identity_app.api.models.Feature
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class MainViewModel @Inject constructor(
    private val apiService: ApiService
) : ViewModel() {

    private val _featureGroups = MutableStateFlow<List<List<Feature>>>(emptyList())
    val featureGroups: StateFlow<List<List<Feature>>> = _featureGroups

    private val _errorMessage = MutableStateFlow<String?>(null)
    val errorMessage: StateFlow<String?> = _errorMessage

    init {
        fetchFeatureGroups()
    }

    fun fetchFeatureGroups(entityId: String? = null) {
        viewModelScope.launch {
            try {
                _errorMessage.value = null // Clear previous error
                val response = apiService.getFeatureGroups(entityId)
                if (response.isSuccessful && response.body() != null) {
                    _featureGroups.value = response.body()!!
                } else {
                    _errorMessage.value = "Error fetching feature groups: ${response.code()}"
                }
            } catch (e: Exception) {
                _errorMessage.value = "Network error: ${e.localizedMessage}"
            }
        }
    }

    // Function to submit an answered feature
    /*
    fun submitFeatureAnswer(entityId: String, featureId: String, selectedOption: String) {
        viewModelScope.launch {
            try {
                _errorMessage.value = null
                val request = SubmitFeatureAnswerRequest(featureId, selectedOption)
                val response = apiService.submitFeatureAnswer(entityId, request)
                if (response.isSuccessful) {
                    // Handle success, maybe update a list of ranked features or trigger a UI update
                    Log.d("MainViewModel", "Feature answer submitted successfully")
                } else {
                    _errorMessage.value = "Error submitting answer: ${response.code()}"
                }
            } catch (e: Exception) {
                _errorMessage.value = "Network error: ${e.localizedMessage}"
            }
        }
    }
    */

    // You can add more functions here to interact with other API endpoints
    // For example, to register an entity, which will be needed after some polls:
    /*
    fun registerEntity(name: String, characteristics: Map<String, String>) {
        viewModelScope.launch {
            try {
                val request = RegisterEntityRequest(name, characteristics)
                val response = apiService.registerEntity(request)
                if (response.isSuccessful) {
                    // Handle success, e.g., save entity ID, navigate to dashboard
                    Log.d("MainViewModel", "Entity registered: ${response.body()?.id}")
                } else {
                    _errorMessage.value = "Error registering entity: ${response.code()}"
                }
            } catch (e: Exception) {
                _errorMessage.value = "Network error: ${e.localizedMessage}"
            }
        }
    }
    */
}
