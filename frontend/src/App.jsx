import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [file, setFile] = useState(null)
  const [targetColumn, setTargetColumn] = useState('')
  const [language, setLanguage] = useState('English')
  const [message, setMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [analysisResult, setAnalysisResult] = useState(null)

  useEffect(() => {
    // Cleanup generated files on component mount (refresh)
    axios.delete('http://localhost:8002/cleanup')
      .then(response => console.log('Cleanup on refresh:', response.data))
      .catch(error => console.error('Cleanup failed:', error))
  }, [])

  const handleFileChange = (event) => {
    setFile(event.target.files[0])
    setAnalysisResult(null)
    setMessage('')
  }

  const handleColumnChange = (event) => {
    setTargetColumn(event.target.value)
  }

  const handleLanguageChange = (event) => {
    setLanguage(event.target.value)
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!file || !targetColumn || !language) {
      setMessage('Please select a file, enter a target column, and select a language.')
      return
    }

    setIsLoading(true)
    setMessage('')
    setAnalysisResult(null)

    const formData = new FormData()
    formData.append('file', file)
    formData.append('target_column', targetColumn)
    formData.append('language', language)

    try {
      const response = await axios.post('http://localhost:8002/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 120000, // 120s timeout for video generation
      })

      if (response.data.error) {
        setMessage(`Error: ${response.data.error}`)
      } else {
        setMessage(response.data.warning
          ? `Analysis complete! Warning: ${response.data.warning}`
          : 'Analysis complete! Video generated successfully!')
      }
      console.log('Response data:', response.data)
      setAnalysisResult(response.data)
    } catch (error) {
      console.error('Error uploading file:', error)
      if (error.response) {
        setMessage(`Error: ${error.response.data.error || JSON.stringify(error.response.data)}`)
      } else if (error.request) {
        setMessage('Error: Cannot connect to server. Is the backend running on port 8002?')
      } else {
        setMessage(`Error: ${error.message}`)
      }
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="container">
      <h1>CSV Analysis Engine</h1>
      <form onSubmit={handleSubmit} className="upload-form">
        <div className="form-group">
          <label htmlFor="file-upload">Choose CSV File:</label>
          <input
            type="file"
            id="file-upload"
            accept=".csv"
            onChange={handleFileChange}
          />
          <span className="file-notice">⚠️ Maximum file size: 2MB</span>
        </div>

        <div className="form-group">
          <label htmlFor="column-input">Target Column:</label>
          <input
            type="text"
            id="column-input"
            value={targetColumn}
            onChange={handleColumnChange}
            placeholder="e.g., outcome"
          />
        </div>

        <div className="form-group">
          <label htmlFor="language-input">Narration Language:</label>
          <input
            type="text"
            id="language-input"
            value={language}
            onChange={handleLanguageChange}
            placeholder="e.g., English, Spanish, Hindi"
          />
        </div>

        <button type="submit" disabled={isLoading}>
          {isLoading ? '⏳ Generating video... (up to 60s)' : 'Analyze'}
        </button>
      </form>
      {message && <p className="message">{message}</p>}

      {analysisResult && analysisResult.analysis && (
        <div className="results">
          <h2>Feature Importance</h2>
          <ul>
            {Object.entries(analysisResult.analysis).map(([feature, score]) => (
              <li key={feature}>
                <strong>{feature}</strong>: {score.toFixed(4)}
              </li>
            ))}
          </ul>

          {analysisResult.script_text && (
            <div className="script">
              <h3>Generated Script</h3>
              <p>{analysisResult.script_text}</p>
            </div>
          )}

          {analysisResult.video_filename && (
            <div className="video-container">
              <h3>Generated Video</h3>
              <video controls width="100%">
                <source src={`http://localhost:8002/temp/${analysisResult.video_filename}`} type="video/mp4" />
                Your browser does not support the video tag.
              </video>
              <a
                href={`http://localhost:8002/temp/${analysisResult.video_filename}`}
                download={analysisResult.video_filename}
                className="download-btn"
              >
                📥 Download Video
              </a>
            </div>
          )}

          {analysisResult.audio_filename && !analysisResult.video_filename && (
            <div className="audio-container">
              <h3>Generated Audio</h3>
              <audio controls>
                <source src={`http://localhost:8002/temp/${analysisResult.audio_filename}`} type="audio/mpeg" />
                Your browser does not support the audio tag.
              </audio>
              <a
                href={`http://localhost:8002/temp/${analysisResult.audio_filename}`}
                download={analysisResult.audio_filename}
                className="download-btn"
              >
                📥 Download Audio
              </a>
            </div>
          )}
        </div>
      )}
    </div>
  )



}

export default App
