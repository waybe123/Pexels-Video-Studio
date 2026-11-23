import { useEffect, useState } from 'react'
import { motion } from 'motion/react'
import {
  Hourglass, Search, ScanLine, CheckCircle2,
  XCircle, Timer, HardDrive, Circle, ShieldCheck,
  ArrowLeft, AlertCircle, Download, LoaderCircle
} from 'lucide-react'

function formatTime(seconds) {
  const total = Math.max(0, Math.floor(seconds || 0))
  const hours = Math.floor(total / 3600)
  const minutes = Math.floor((total % 3600) / 60)
  const remaining = total % 60

  return [
    ...(hours ? [hours] : []),
    minutes,
    remaining
  ].map(n => String(n).padStart(2, '0')).join(':')
}

export default function Processing({
  job, category = 'automotive', videoCount, quality, streamError, onBack,
  onDownload, onCancel, actionBusy, actionError
}) {
  const activeCategory = job?.category || category

  const [backgroundIndex, setBackgroundIndex] = useState(0)

  useEffect(() => {
    const firstImages = [
      '/analysis/automotive/01.jpg',
      '/analysis/aviation/01.jpg',
      '/analysis/marine/01.jpg',
      '/analysis/architecture/01.jpg',
      '/analysis/nature/01.jpg'
    ]

    firstImages.forEach(src => {
      const img = new Image()
      img.src = src
      if (img.decode) {
        img.decode().catch(() => {})
      }
    })
  }, [])

  useEffect(() => {
    if (!['automotive', 'aviation', 'marine', 'architecture', 'nature'].includes(activeCategory)) return

    const timer = setInterval(() => {
      setBackgroundIndex(index => (index + 1) % (activeCategory === 'nature' ? 7 : activeCategory === 'architecture' ? 8 : activeCategory === 'marine' ? 8 : activeCategory === 'aviation' ? 10 : 13))
    }, 8000)

    return () => clearInterval(timer)
  }, [activeCategory])
  const categoryName = activeCategory === 'aviation' ? 'Aviation' : activeCategory === 'marine' ? 'Marine' : activeCategory === 'architecture' ? 'Architecture' : activeCategory === 'nature' ? 'Nature' : 'Automotive'
  const status = job?.status || 'queued'
  const stage = job?.stage || 'starting'
  const target = job?.target_count || Number(videoCount)
  const approved = job?.approved || 0

  const percent = Math.min(
    100,
    Math.floor(approved / Math.max(target, 1) * 100)
  )

  const ready = status === 'ready'
  const failed = status === 'error'
  const empty = status === 'no_results'
  const terminal = ready || failed || empty

  const stages = [
    {
      label: 'Pexels video discovery',
      active: ['starting', 'searching'].includes(stage),
      done: !['starting', 'searching'].includes(stage)
    },
    {
      label: `${categoryName} & AI content analysis`,
      active: ['loading_models', 'analyzing'].includes(stage),
      done: status === 'planning' || ready || empty
    },
    {
      label: 'Download size calculation',
      active: status === 'planning',
      done: ready
    }
  ]

  const metrics = [
    [Search, 'Discovered', job?.discovered || 0, 'neutral'],
    [ScanLine, 'Analyzed', job?.analyzed || 0, 'orange'],
    [CheckCircle2, 'Approved', approved, 'green'],
    [XCircle, 'Rejected', job?.rejected || 0, 'red']
  ]

  return (
    <div className="processing-layout">

      {['automotive', 'aviation', 'marine', 'architecture', 'nature'].includes(activeCategory) && (
        <div className="analysis-cinematic-background" aria-hidden="true">
          {Array.from({ length: activeCategory === 'nature' ? 7 : activeCategory === 'architecture' ? 8 : activeCategory === 'marine' ? 8 : activeCategory === 'aviation' ? 10 : 13 }, (_, index) => (
            <div
              key={index}
              className={
                'analysis-background-image' +
                (backgroundIndex === index ? ' active' : '')
              }
              style={{
                backgroundImage:
                  `url(/analysis/${activeCategory}/${String(index + 1).padStart(2, '0')}.jpg)`,
                zIndex: backgroundIndex === index ? 2 : 1,
                animationDelay: backgroundIndex === 0 && index === 0
                  ? '0.6s'
                  : '0s'
              }}
            />
          ))}
          <div className="analysis-background-overlay" />
        </div>
      )}


      <div className="category-topline">
        <span className="selected-category">
          <ScanLine size={18} />
          {categoryName.toUpperCase()} ANALYSIS
        </span>
        <span className="step-label">STEP 04 / 04</span>
      </div>

      <div className={`logo-box ${ready ? 'success-logo' : ''}`}>
        {ready || empty ? (
          <CheckCircle2 size={44} />
        ) : failed ? (
          <AlertCircle size={44} />
        ) : (
          <Hourglass size={44} className="animated-hourglass" />
        )}
      </div>

      <h2 className="page-heading">
        {ready ? 'Analysis Complete' :
          failed ? 'Analysis Failed' :
          empty ? 'No Approved Videos' :
          'Analyzing Videos'}
      </h2>

      <p className="subtitle">
        {ready
          ? 'Your approved video collection is ready.'
          : failed
          ? 'The analysis could not be completed.'
          : empty
          ? 'No videos passed the content filters.'
          :  `Finding and verifying ${categoryName.toLowerCase()} footage...`}
      </p>

      <motion.div
        className="processing-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="progress-heading">
          <span>Collection progress</span>
          <strong>{percent}%</strong>
        </div>

        <div className="analysis-progress-track">
          <motion.div
            className={`analysis-progress-fill ${ready ? 'green-fill' : ''}`}
            animate={{ width: `${percent}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>

        <div className="progress-caption">
          <span>{approved} / {target} approved videos</span>
          <span>Minimum {quality}</span>
        </div>

        <div className="metric-grid">
          {metrics.map(([Icon, label, value, color]) => (
            <div className={`metric-card ${color}`} key={label}>
              <div className="metric-label">
                <Icon size={17} />
                {label}
              </div>

              <motion.strong
                key={value}
                initial={{ opacity: 0.6, y: 4 }}
                animate={{ opacity: 1, y: 0 }}
              >
                {value.toLocaleString('en-US')}
              </motion.strong>
            </div>
          ))}
        </div>

        <div className="pipeline-stages">
          {stages.map(item => (
            <div className="pipeline-stage" key={item.label}>
              {failed ? (
                <Circle size={18} className="stage-waiting" />
              ) : item.done ? (
                <CheckCircle2 size={18} className="stage-completed" />
              ) : item.active ? (
                <Hourglass size={18} className="animated-hourglass stage-active" />
              ) : (
                <Circle size={18} className="stage-waiting" />
              )}

              <span>{item.label}</span>

              <small className={
                !failed && item.done ? 'stage-completed' :
                !failed && item.active ? 'stage-active' :
                'stage-waiting'
              }>
                {failed ? 'Stopped' :
                  item.done ? 'Completed' :
                  item.active ? 'Processing' :
                  'Waiting'}
              </small>
            </div>
          ))}
        </div>

        <div className="elapsed-row">
          <Timer size={20} />
          <span>Elapsed time</span>
          <strong>{formatTime(job?.elapsed_seconds)}</strong>
        </div>

        {ready && (
          <div className="ready-summary">
            <HardDrive size={25} />
            <div>
              <span>Estimated download size</span>
              <strong>{job.download_size_gb.toFixed(2)} GB</strong>

              {job.unknown_size_count > 0 && (
                <small>
                  {job.unknown_size_count} videos with unknown size
                </small>
              )}
            </div>
          </div>
        )}

        {ready && (
          <>
            <button
              className="primary-button ready-download"
              disabled={actionBusy}
              onClick={onDownload}
            >
              {actionBusy ? (
                <LoaderCircle size={20} className="spinner" />
              ) : (
                <Download size={20} />
              )}
              Ready for Download
            </button>

            <button
              className="cancel-collection"
              disabled={actionBusy}
              onClick={onCancel}
            >
              Cancel Collection
            </button>
          </>
        )}

        {actionError && (
          <div className="connection-error" role="alert">
            <AlertCircle size={17} />
            {actionError}
          </div>
        )}

        {job?.error && (
          <div className="connection-error">
            <AlertCircle size={17} />
            {job.error}
          </div>
        )}

        {streamError && !terminal && (
          <div className="connection-error">
            <AlertCircle size={17} />
            {streamError}
          </div>
        )}

        <div className="security-note">
          <ShieldCheck size={15} />
          AI content screening enabled
        </div>
      </motion.div>

      {(failed || empty) && (
        <button className="back-button" onClick={onBack}>
          <ArrowLeft size={16} />
          Back to settings
        </button>
      )}

    </div>
  )
}
