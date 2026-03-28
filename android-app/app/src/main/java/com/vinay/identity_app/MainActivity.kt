package com.vinay.identity_app

import android.os.Bundle
import android.util.Log
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.lifecycle.lifecycleScope
import com.vinay.identity_app.api.models.Feature
import com.vinay.identity_app.viewmodels.MainViewModel
import dagger.hilt.android.AndroidEntryPoint
import kotlinx.coroutines.launch

@AndroidEntryPoint
class MainActivity : AppCompatActivity() {

    private val mainViewModel: MainViewModel by viewModels()
    private val TAG = "MainActivity"

    private lateinit var tvWelcomeInstructions: TextView
    private lateinit var tvPollQuestion: TextView
    private lateinit var tvOption1: TextView
    private lateinit var tvOption2: TextView
    private lateinit var tvOption3: TextView
    private lateinit var tvIdentityVectorViz: TextView
    private lateinit var tvStatusFeedback: TextView
    private lateinit var btnSkipGroup: Button

    private var currentFeatureGroups: List<List<Feature>> = emptyList()
    private var currentGroupIndex = 0

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_main)
        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main)) { v, insets ->
            val systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom)
            insets
        }

        bindViews()
        setupListeners()
        observeViewModel()

        // Initial fetch of feature groups when the activity is created
        mainViewModel.fetchFeatureGroups() // Changed from fetchCharacteristics to fetchFeatureGroups
    }

    private fun bindViews() {
        tvWelcomeInstructions = findViewById(R.id.tv_welcome_instructions)
        tvPollQuestion = findViewById(R.id.tv_poll_question)
        tvOption1 = findViewById(R.id.tv_option_1)
        tvOption2 = findViewById(R.id.tv_option_2)
        tvOption3 = findViewById(R.id.tv_option_3)
        tvIdentityVectorViz = findViewById(R.id.tv_identity_vector_viz)
        tvStatusFeedback = findViewById(R.id.tv_status_feedback)
        btnSkipGroup = findViewById(R.id.btn_skip_group)
    }

    private fun setupListeners() {
        tvOption1.setOnClickListener { handleOptionSelected(0) }
        tvOption2.setOnClickListener { handleOptionSelected(1) }
        tvOption3.setOnClickListener { handleOptionSelected(2) }
        btnSkipGroup.setOnClickListener { skipCurrentGroup() }
    }

    private fun observeViewModel() {
        lifecycleScope.launch {
            mainViewModel.featureGroups.collect { groups ->
                if (groups.isNotEmpty()) {
                    currentFeatureGroups = groups
                    displayCurrentFeatureGroup()
                } else if (mainViewModel.errorMessage.value == null) {
                    tvStatusFeedback.text = "No new feature groups available. You might need to register."
                }
            }
        }

        lifecycleScope.launch {
            mainViewModel.errorMessage.collect { errorMessage ->
                errorMessage?.let { msg ->
                    Log.e(TAG, "API Error: $msg")
                    tvStatusFeedback.text = "Error: $msg"
                    Toast.makeText(this@MainActivity, "Error: $msg", Toast.LENGTH_LONG).show()
                }
            }
        }
    }

    private fun displayCurrentFeatureGroup() {
        if (currentFeatureGroups.isEmpty()) return

        val group = currentFeatureGroups[currentGroupIndex]
        if (group.size >= 3) {
            tvPollQuestion.text = "Which of these is most important to you?"
            tvOption1.text = "[1] ${group[0].name}: ${group[0].description}"
            tvOption2.text = "[2] ${group[1].name}: ${group[1].description}"
            tvOption3.text = "[3] ${group[2].name}: ${group[2].description}"
            tvOption1.tag = group[0] // Store Feature object in tag
            tvOption2.tag = group[1]
            tvOption3.tag = group[2]
            tvStatusFeedback.text = ""
        } else {
            // Handle groups with less than 3 features if necessary, or just skip
            skipCurrentGroup()
        }
    }

    private fun handleOptionSelected(optionIndex: Int) {
        val selectedFeature = when (optionIndex) {
            0 -> tvOption1.tag as? Feature
            1 -> tvOption2.tag as? Feature
            2 -> tvOption3.tag as? Feature
            else -> null
        }

        selectedFeature?.let { feature ->
            // For now, let's just log and move to the next group
            Log.d(TAG, "Selected Feature: ${feature.name}")
            // In a real scenario, you'd call a ViewModel function here to submit the answer
            // mainViewModel.submitFeatureAnswer(entityId, feature.id, feature.optionA or optionB based on choice)

            tvStatusFeedback.text = "Selected: ${feature.name}. Moving to next set..."
            moveToNextFeatureGroup()
        } ?: run {
            tvStatusFeedback.text = "Please select a valid option."
        }
    }

    private fun skipCurrentGroup() {
        tvStatusFeedback.text = "Skipped current group. Moving to next set..."
        moveToNextFeatureGroup()
    }

    private fun moveToNextFeatureGroup() {
        currentGroupIndex++
        if (currentGroupIndex < currentFeatureGroups.size) {
            displayCurrentFeatureGroup()
        } else {
            tvStatusFeedback.text = "No more feature groups. Please consider registering!"
            // Here you would prompt the user to register
            // For now, let's re-fetch or clear the screen
            mainViewModel.fetchFeatureGroups() // Re-fetch for continuous polling
        }
    }

    // Placeholder for ASCII visualization logic
    private fun updateIdentityVectorVisualization(featuresAnswered: Int) {
        // This will be more complex later, for now just a simple indicator
        val base = "[----------]"
        val filled = "#".repeat(featuresAnswered.coerceAtMost(base.length))
        val viz = filled + base.substring(filled.length)
        tvIdentityVectorViz.text = "Current ID: $viz ($featuresAnswered polls)"
    }
}
