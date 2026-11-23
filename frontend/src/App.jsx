import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'motion/react'
import { Clapperboard, KeyRound, ArrowRight, Eye, EyeOff, LoaderCircle, ShieldCheck, AlertCircle, CheckCircle2, CarFront, Plane, Ship, Building2, Trees, ArrowUpRight, ArrowLeft, Film, ScanLine, Monitor, Play, SlidersHorizontal } from 'lucide-react'
import './App.css'
import Processing from './Processing'
import DownloadScreen from './Download'

function App() {
  const [step, setStep] = useState('welcome')
  const [category, setCategory] = useState('automotive')

  const [apiKey, setApiKey] = useState('')
  const [showKey, setShowKey] = useState(false)
  const [connecting, setConnecting] = useState(false)
  const [error, setError] = useState('')
  const [connected, setConnected] = useState(false)

  const [videoCount, setVideoCount] = useState('100')
  const [quality, setQuality] = useState('1080p')

  const [jobId, setJobId] = useState(null)
  const [job, setJob] = useState(null)
  const [starting, setStarting] = useState(false)
  const [analysisError, setAnalysisError] = useState('')
  const [streamError, setStreamError] = useState('')

  const [actionBusy, setActionBusy] = useState(false)
  const [actionError, setActionError] = useState('')

  function returnToSettings() {
    setJobId(null)
    setJob(null)
    setActionError('')
    setStreamError('')
    setAnalysisError('')
    setStep('settings')
  }

  async function collectionAction(action) {
    if (!jobId || actionBusy || job?.status !== 'ready') return

    setActionBusy(true)
    setActionError('')

    try {
      const response = await fetch(
        `./api/jobs/${jobId}/${action}`,
        { method: 'POST' }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to complete the request.'
        )
      }

      if (action === 'download') {
        setJob(previous => ({
          ...previous,
          status: 'downloading',
          stage: 'downloading',
          elapsed_seconds: 0,
          downloaded: 0,
          processed: 0,
          failed: 0,
          safety_blocked: 0
        }))

        setStreamError('')
        setStep('downloading')

      } else {
        returnToSettings()
      }

    } catch (err) {
      setActionError(err.message)
    } finally {
      setActionBusy(false)
    }
  }



  async function resumeExistingAnalysis() {
    setStarting(true)
    setAnalysisError('')

    try {
      const response = await fetch(
        './api/jobs/c21817f55aa249269c381f651203a16a',
        { cache: 'no-store' }
      )

      if (!response.ok) {
        throw new Error('Previous analysis is no longer available.')
      }

      const data = await response.json()

      if (data.category !== 'aviation') {
        throw new Error('Saved job is not an Aviation analysis.')
      }

      if (data.status !== 'ready') {
        throw new Error(
          `Saved job is not ready. Current status: ${data.status}`
        )
      }

      setCategory('aviation')
      setVideoCount(String(data.target_count))
      setQuality(data.quality)
      setJob(data)
      setJobId(data.job_id)
      setStreamError('')
      setActionError('')
      setStep('processing')

    } catch (err) {
      setAnalysisError(err.message)
    } finally {
      setStarting(false)
    }
  }

  async function startAnalysis() {
    if (!validCount || starting) return

    setStarting(true)
    setAnalysisError('')
    setStreamError('')

    try {
      const response = await fetch('./api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          api_key: apiKey.trim(),
          category,
          target_count: Number(videoCount),
          quality
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to start analysis.'
        )
      }

      setJob(null)
      setJobId(data.job_id)
      setStep('processing')

    } catch (err) {
      setAnalysisError(err.message)
    } finally {
      setStarting(false)
    }
  }

  useEffect(() => {
    if (!jobId ||
        !['processing', 'downloading'].includes(step)) return

    let stopped = false
    let polling = null
    let inFlight = false

    const terminalStates = [
      'ready', 'error', 'no_results',
      'completed', 'cancelled'
    ]

    const stream = new EventSource(
      `./api/jobs/${jobId}/events`
    )

    function update(data) {
      if (stopped) return

      setJob(data)
      setStreamError('')

      if (terminalStates.includes(data.status)) {
        stream.close()
        clearInterval(polling)
        polling = null
      }
    }

    async function poll() {
      if (stopped || inFlight) return
      inFlight = true

      try {
        const response = await fetch(
          `./api/jobs/${jobId}`,
          { cache: 'no-store' }
        )

        if (!response.ok) throw new Error()

        update(await response.json())

      } catch {
        if (!stopped) {
          setStreamError(
            'Connection interrupted. Retrying...'
          )
        }
      } finally {
        inFlight = false
      }
    }

    let receivedEvent = false

    const watchdog = setTimeout(() => {
      if (!stopped && !receivedEvent && !polling) {
        stream.close()
        polling = setInterval(poll, 1000)
        poll()
      }
    }, 4000)

    stream.onmessage = (event) => {
      receivedEvent = true
      clearTimeout(watchdog)
      try {
        update(JSON.parse(event.data))
      } catch {
        stream.close()
        if (!polling) {
          polling = setInterval(poll, 1000)
          poll()
        }
      }
    }

    stream.onerror = () => {
      stream.close()

      if (!stopped && !polling) {
        polling = setInterval(poll, 1000)
        poll()
      }
    }

    return () => {
      stopped = true
      stream.close()
      clearInterval(polling)
      clearTimeout(watchdog)
    }

  }, [jobId, step])


  const validCount =
    Number.isInteger(Number(videoCount)) &&
    Number(videoCount) >= 1 &&
    Number(videoCount) <= 10000


  async function connectPexels(event) {
    event.preventDefault()

    if (!apiKey.trim() || connecting || connected) return

    setConnecting(true)
    setError('')

    try {
      const response = await fetch('./api/connect', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          api_key: apiKey.trim()
        }),
        signal: AbortSignal.timeout(40000)
      })

      const data = await response.json()

      if (!response.ok || !data.connected) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Connection failed. Please try again.'
        )
      }

      setConnected(true)

      setTimeout(() => {
        setStep('category')
      }, 800)

    } catch (err) {
      setError(
        err.name === 'TimeoutError'
          ? 'Connection timed out. Please try again.'
          : err.message
      )
    } finally {
      setConnecting(false)
    }
  }


  useEffect(() => {
    const timer = setTimeout(() => {
      setStep('connect')
    }, 3200)

    return () => clearTimeout(timer)
  }, [])

  return (
    <main className="studio">
      <div className="ambient-glow" />
      <div className="background-grid" />

      <header className="studio-header">
        <div className="brand">
          <Clapperboard size={23} />
          <span>PEXELS STUDIO</span>
        </div>
        <span className="version">V1.0</span>
      </header>

      <AnimatePresence mode="wait">

        {step === 'welcome' && (
          <motion.section
            key="welcome"
            className="screen welcome-screen"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0, scale: 1.04 }}
            transition={{ duration: 0.5 }}
          >
            <motion.div
              className="logo-box"
              initial={{ scale: 0.5, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{
                type: 'spring',
                stiffness: 120,
                damping: 12
              }}
            >
              <Clapperboard size={48} />
            </motion.div>

            <motion.p
              className="eyebrow"
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
            >
              WELCOME TO
            </motion.p>

            <motion.h1
              initial={{ opacity: 0, y: 25 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5, duration: 0.7 }}
            >
              Pexels Video
              <span className="gradient-text"> Studio</span>
            </motion.h1>

            <motion.p
              className="subtitle"
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.9 }}
            >
              Discover. Analyze. Download.
            </motion.p>

            <motion.div
              className="loading-container"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 1.1 }}
            >
              <div className="loading-track">
                <motion.div
                  className="loading-fill"
                  initial={{ width: '0%' }}
                  animate={{ width: '100%' }}
                  transition={{
                    duration: 1.8,
                    delay: 1.1,
                    ease: 'easeInOut'
                  }}
                />
              </div>
              <p>Initializing your workspace...</p>
            </motion.div>
          </motion.section>
        )}

        {step === 'connect' && (
          <motion.section
            key="connect"
            className="screen"
            initial={{ opacity: 0, y: 25 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <div className="connection-card">
              <div className="logo-box small">
                <KeyRound size={30} />
              </div>

              <h2>Connect to Pexels</h2>

              <p className="subtitle">
                Enter your API key to get started.
              </p>

              <form onSubmit={connectPexels}>
                <div className="key-input-wrapper">
                  <input
                    type={showKey ? 'text' : 'password'}
                    placeholder="Enter your Pexels API key"
                    aria-label="Pexels API key"
                    autoComplete="off"
                    spellCheck={false}
                    value={apiKey}
                    disabled={connecting || connected}
                    onChange={(event) => {
                      setApiKey(event.target.value)
                      setError('')
                    }}
                  />

                  <button
                    type="button"
                    className="toggle-key"
                    aria-label={showKey ? 'Hide API key' : 'Show API key'}
                    onClick={() => setShowKey(!showKey)}
                  >
                    {showKey ? <EyeOff size={19} /> : <Eye size={19} />}
                  </button>
                </div>

                <AnimatePresence>
                  {error && (
                    <motion.div
                      className="connection-error"
                      role="alert"
                      initial={{ opacity: 0, y: -8 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0 }}
                    >
                      <AlertCircle size={17} />
                      <span>{error}</span>
                    </motion.div>
                  )}
                </AnimatePresence>

                <button
                  type="submit"
                  className={`primary-button ${connected ? 'connected-button' : ''}`}
                  disabled={!apiKey.trim() || connecting || connected}
                >
                  {connecting ? (
                    <>
                      <LoaderCircle size={19} className="spinner" />
                      Connecting to Pexels...
                    </>
                  ) : connected ? (
                    <>
                      <CheckCircle2 size={19} />
                      Connected Successfully
                    </>
                  ) : (
                    <>
                      Connect & Continue
                      <ArrowRight size={19} />
                    </>
                  )}
                </button>
              </form>

              <div className="security-note">
                <ShieldCheck size={15} />
                Your API key is not stored on disk.
              </div>
            </div>
          </motion.section>
        )}

        {step === 'category' && (
          <motion.section
            key="category"
            className="screen category-screen"
            initial={{ opacity: 0, y: 25 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, x: -40 }}
            transition={{ duration: 0.5 }}
          >
            <div className="category-topline">
              <span className="connection-status">
                <span className="online-dot" />
                PEXELS CONNECTED
              </span>
              <span className="step-label">STEP 02 / 04</span>
            </div>

            <motion.div
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 }}
            >
              <p className="eyebrow">EXPLORE YOUR WORKSPACE</p>

              <h2 className="page-heading">
                Choose Your <span className="gradient-text">Category</span>
              </h2>

              <p className="subtitle">
                Select the type of footage you want to discover.
              </p>
            </motion.div>

            <div className="category-grid">
            <motion.button
              type="button"
              className="category-card"
              initial={{ opacity: 0, y: 25 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3, duration: 0.5 }}
              onClick={() => {
                setCategory('automotive')
                setStep('settings')
              }}
            >
              <div className="category-image">
                <CarFront className="car-fallback" size={100} />

                <img
                  src="./automotive.jpg"
                  alt="Automotive footage"
                  onError={(event) => {
                    event.currentTarget.style.display = 'none'
                  }}
                />

                <div className="image-overlay" />

                <div className="category-image-tag">
                  <span className="online-dot" />
                  AVAILABLE
                </div>

                <div className="category-image-icon">
                  <CarFront size={30} />
                </div>
              </div>

              <div className="category-content">
                <div className="category-title-row">
                  <h3>Automotive</h3>
                  <ArrowUpRight size={25} />
                </div>

                <p className="category-description">
                  Discover and analyze high-quality automotive footage
                  with AI-powered content filtering.
                </p>

                <div className="category-stats">
                  <div>
                    <strong>20</strong>
                    <span>Car brands</span>
                  </div>
                  <div>
                    <strong>34</strong>
                    <span>Search queries</span>
                  </div>
                  <div>
                    <strong>4K</strong>
                    <span>Max resolution</span>
                  </div>
                </div>

                <div className="category-select">
                  Select Automotive
                  <ArrowRight size={19} />
                </div>
              </div>
            </motion.button>


            <motion.button
              type="button"
              className="category-card"
              initial={{ opacity: 0, y: 25 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4, duration: 0.5 }}
              onClick={() => {
                setCategory('aviation')
                setStep('settings')
              }}
            >
              <div className="category-image">
                <Plane className="car-fallback" size={100} />

                <img
                  src="./aviation.jpg"
                  alt="Aviation footage"
                  onError={(event) => {
                    event.currentTarget.style.display = 'none'
                  }}
                />

                <div className="image-overlay" />

                <div className="category-image-tag">
                  <span className="online-dot" />
                  AVAILABLE
                </div>

                <div className="category-image-icon">
                  <Plane size={30} />
                </div>
              </div>

              <div className="category-content">
                <div className="category-title-row">
                  <h3>Aviation</h3>
                  <ArrowUpRight size={25} />
                </div>

                <p className="category-description">
                  Discover commercial aircraft, military jets,
                  helicopters and cinematic aviation footage
                  with AI-powered content filtering.
                </p>

                <div className="category-stats">
                  <div>
                    <strong>34</strong>
                    <span>Search queries</span>
                  </div>
                  <div>
                    <strong>5</strong>
                    <span>Preview frames</span>
                  </div>
                  <div>
                    <strong>4K</strong>
                    <span>Max resolution</span>
                  </div>
                </div>

                <div className="category-select">
                  Select Aviation
                  <ArrowRight size={19} />
                </div>
              </div>
            </motion.button>

            <motion.button
              type="button"
              className="category-card"
              initial={{ opacity: 0, y: 25 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5, duration: 0.5 }}
              onClick={() => {
                setCategory('marine')
                setStep('settings')
              }}
            >
              <div className="category-image">
                <Ship className="car-fallback" size={100} />

                <img
                  src="./marine.jpg"
                  alt="Marine footage"
                  onError={(event) => {
                    event.currentTarget.style.display = 'none'
                  }}
                />

                <div className="image-overlay" />

                <div className="category-image-tag">
                  <span className="online-dot" />
                  AVAILABLE
                </div>

                <div className="category-image-icon">
                  <Ship size={30} />
                </div>
              </div>

              <div className="category-content">
                <div className="category-title-row">
                  <h3>Marine</h3>
                  <ArrowUpRight size={25} />
                </div>

                <p className="category-description">
                  Discover yachts, ships, submarines,
                  naval vessels and cinematic maritime footage
                  with AI-powered content filtering.
                </p>

                <div className="category-stats">
                  <div>
                    <strong>36</strong>
                    <span>Search queries</span>
                  </div>
                  <div>
                    <strong>5</strong>
                    <span>Preview frames</span>
                  </div>
                  <div>
                    <strong>4K</strong>
                    <span>Max resolution</span>
                  </div>
                </div>

                <div className="category-select">
                  Select Marine
                  <ArrowRight size={19} />
                </div>
              </div>
            </motion.button>

            <motion.button
              type="button"
              className="category-card"
              initial={{ opacity: 0, y: 25 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.6, duration: 0.5 }}
              onClick={() => {
                setCategory('architecture')
                setStep('settings')
              }}
            >
              <div className="category-image">
                <Building2 className="car-fallback" size={100} />
                <img
                  src="./architecture.jpg"
                  alt="Architecture footage"
                  onError={(event) => {
                    event.currentTarget.style.display = 'none'
                  }}
                />
                <div className="image-overlay" />
                <div className="category-image-tag">
                  <span className="online-dot" />
                  AVAILABLE
                </div>
                <div className="category-image-icon">
                  <Building2 size={30} />
                </div>
              </div>

              <div className="category-content">
                <div className="category-title-row">
                  <h3>Architecture</h3>
                  <ArrowUpRight size={25} />
                </div>
                <p className="category-description">
                  Discover modern villas, skyscrapers, luxury interiors,
                  historic buildings and cinematic architectural footage
                  with AI-powered content filtering.
                </p>
                <div className="category-stats">
                  <div>
                    <strong>36</strong>
                    <span>Search queries</span>
                  </div>
                  <div>
                    <strong>5</strong>
                    <span>Preview frames</span>
                  </div>
                  <div>
                    <strong>4K</strong>
                    <span>Max resolution</span>
                  </div>
                </div>
                <div className="category-select">
                  Select Architecture
                  <ArrowRight size={19} />
                </div>
              </div>
            </motion.button>

            <motion.button
              type="button"
              className="category-card"
              initial={{ opacity: 0, y: 25 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.7, duration: 0.5 }}
              onClick={() => {
                setCategory('nature')
                setStep('settings')
              }}
            >
              <div className="category-image">
                <Trees className="car-fallback" size={100} />

                <img
                  src="./nature.jpg"
                  alt="Nature footage"
                  onError={(event) => {
                    event.currentTarget.style.display = 'none'
                  }}
                />

                <div className="image-overlay" />

                <div className="category-image-tag">
                  <span className="online-dot" />
                  AVAILABLE
                </div>

                <div className="category-image-icon">
                  <Trees size={30} />
                </div>
              </div>

              <div className="category-content">
                <div className="category-title-row">
                  <h3>Nature</h3>
                  <ArrowUpRight size={25} />
                </div>

                <p className="category-description">
                  Discover forests, mountains, waterfalls,
                  oceans, wildlife and cinematic natural landscapes
                  with AI-powered content filtering.
                </p>

                <div className="category-stats">
                  <div>
                    <strong>36</strong>
                    <span>Search queries</span>
                  </div>
                  <div>
                    <strong>5</strong>
                    <span>Preview frames</span>
                  </div>
                  <div>
                    <strong>4K</strong>
                    <span>Max resolution</span>
                  </div>
                </div>

                <div className="category-select">
                  Select Nature
                  <ArrowRight size={19} />
                </div>
              </div>
            </motion.button>

            </div>

            <button
              className="back-button"
              onClick={() => {
                setConnected(false)
                setShowKey(false)
                setStep('connect')
              }}
            >
              <ArrowLeft size={16} />
              Back to connection
            </button>
          </motion.section>
        )}

        {step === 'settings' && (
          <motion.section
            key="settings"
            className="screen settings-screen"
            initial={{ opacity: 0, x: 40 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -40 }}
            transition={{ duration: 0.5 }}
          >
            <div className="category-topline">
              <span className="selected-category">
                {category === 'aviation'
                  ? <Plane size={18} />
                  : category === 'marine'
                  ? <Ship size={18} />
                  : category === 'architecture'
                  ? <Building2 size={18} />
                  : category === 'nature'
                  ? <Trees size={18} />
                  : <CarFront size={18} />}
                {category.toUpperCase()}
              </span>

              <span className="step-label">STEP 03 / 04</span>
            </div>

            <div className="logo-box small">
              <SlidersHorizontal size={30} />
            </div>

            <h2 className="page-heading">
              Configure Your
              <span className="gradient-text"> Search</span>
            </h2>

            <p className="subtitle">
              Customize your video collection.
            </p>

            <motion.div
              className="settings-card"
              initial={{ opacity: 0, y: 25 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <div className="setting-group">
                <label className="setting-title" htmlFor="video-count">
                  <Film size={20} />
                  Target Video Count
                </label>

                <p className="setting-description">
                  Number of approved videos to collect.
                </p>

                <input
                  id="video-count"
                  className="count-input"
                  type="number"
                  min="1"
                  max="10000"
                  step="1"
                  value={videoCount}
                  onChange={(event) => {
                    setVideoCount(event.target.value)
                  }}
                />

                <div className="count-presets">
                  {[10, 50, 100, 500].map((count) => (
                    <button
                      key={count}
                      type="button"
                      className={
                        Number(videoCount) === count
                          ? 'preset active'
                          : 'preset'
                      }
                      onClick={() => setVideoCount(String(count))}
                    >
                      {count}
                    </button>
                  ))}
                </div>

                {!validCount && (
                  <p className="validation-error">
                    Enter a whole number between 1 and 10,000.
                  </p>
                )}
              </div>

              <div className="setting-group divided">
                <div className="setting-title">
                  <Monitor size={20} />
                  Minimum Resolution
                </div>

                <p className="setting-description">
                  Select the minimum acceptable video quality.
                </p>

                <div className="resolution-options">
                  {[
                    ['720p', 'HD', '1280 x 720'],
                    ['1080p', 'Full HD', '1920 x 1080'],
                    ['4K', 'Ultra HD', '3840 x 2160']
                  ].map(([value, label, dimensions]) => (
                    <button
                      key={value}
                      type="button"
                      aria-pressed={quality === value}
                      className={
                        quality === value
                          ? 'resolution-option active'
                          : 'resolution-option'
                      }
                      onClick={() => setQuality(value)}
                    >
                      {quality === value && (
                        <CheckCircle2
                          size={15}
                          className="resolution-check"
                        />
                      )}

                      <Monitor size={24} />
                      <strong>{value}</strong>
                      <span>{label}</span>
                      <small>{dimensions}</small>
                    </button>
                  ))}
                </div>
              </div>

              <div className="filter-status">
                <ShieldCheck size={28} />

                <div>
                  <strong>AI Content Filtering</strong>
                  <p>
                    {category === 'aviation'
                      ? 'Aviation detection and synthetic video screening.'
                      : category === 'marine'
                      ? 'Marine detection and synthetic video screening.'
                      : category === 'architecture'
                      ? 'Architecture detection and synthetic video screening.'
                      : category === 'nature'
                      ? 'Nature detection and synthetic video screening.'
                      : 'Automotive detection and synthetic video screening.'}
                  </p>
                </div>

                <span className="filter-active">ACTIVE</span>
              </div>

              
              <button
                type="button"
                className="back-button"
                onClick={resumeExistingAnalysis}
                disabled={starting}
                style={{
                  width: '100%',
                  justifyContent: 'center',
                  marginBottom: 16
                }}
              >
                Resume Existing Aviation Analysis
              </button>

<button
                type="button"
                className="primary-button start-analysis"
                disabled={!validCount || starting}
                onClick={startAnalysis}
              >
                {starting ? (
                  <>
                    <LoaderCircle size={19} className="spinner" />
                    Starting Analysis...
                  </>
                ) : (
                  <>
                    <Play size={19} />
                    Start Analysis
                    <ArrowRight size={19} />
                  </>
                )}
              </button>

              {analysisError && (
                <div className="connection-error" role="alert">
                  <AlertCircle size={17} />
                  {analysisError}
                </div>
              )}

              <p className="settings-note">
                Downloads require your approval after analysis.
              </p>
            </motion.div>

            <button
              className="back-button"
              onClick={() => setStep('category')}
            >
              <ArrowLeft size={16} />
              Back to categories
            </button>
          </motion.section>
        )}

        {step === 'processing' && (
          <motion.section
            key="processing"
            className="screen processing-screen"
            initial={{ opacity: 0, y: 25 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <Processing
              job={job}
              category={category}
              videoCount={videoCount}
              quality={quality}
              streamError={streamError}
              onBack={returnToSettings}
              onDownload={() => collectionAction('download')}
              onCancel={() => collectionAction('cancel')}
              actionBusy={actionBusy}
              actionError={actionError}
            />
          </motion.section>
        )}

        {step === 'downloading' && (
          <motion.section
            key="downloading"
            className="screen processing-screen"
            initial={{ opacity: 0, y: 25 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <DownloadScreen
              job={job}
              category={category}
              streamError={streamError}
              onNewSearch={returnToSettings}
            />
          </motion.section>
        )}

      </AnimatePresence>

      <footer>
        AI-POWERED VIDEO DISCOVERY
      </footer>
    </main>
  )
}

export default App
