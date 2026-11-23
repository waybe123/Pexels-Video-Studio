import { motion } from 'motion/react'
import {
  Download, CheckCircle2, XCircle,
  ShieldCheck, Hourglass, Timer,
  FolderOpen, RotateCcw, AlertCircle
} from 'lucide-react'

function formatTime(seconds) {
  const total = Math.max(0, Math.floor(seconds || 0))

  return [
    Math.floor(total / 3600),
    Math.floor((total % 3600) / 60),
    total % 60
  ].map(n => String(n).padStart(2, '0')).join(':')
}

export default function DownloadScreen({
  job, category = 'automotive', streamError, onNewSearch
}) {
  const activeCategory = ['automotive', 'aviation', 'marine', 'architecture', 'nature'].includes(job?.category || category) ? (job?.category || category) : 'automotive'
  const completed = job?.status === 'completed'
  const failed = job?.status === 'error'

  const total = job?.approved || 0
  const processed = job?.processed || 0
  const downloaded = job?.downloaded || 0
  const newDownloads = job?.new_downloads ?? downloaded
  const alreadyDownloaded = job?.already_downloaded ?? 0
  const blocked = job?.safety_blocked || 0
  const errors = job?.failed || 0

  const successful = completed && downloaded === total && total > 0

  const percent = Math.min(
    100,
    Math.floor(processed / Math.max(total, 1) * 100)
  )

  return (
    <div className="processing-layout">

      <div className="category-topline">
        <span className="selected-category">
          <Download size={18} />
          VIDEO COLLECTION
        </span>
        <span className="step-label">
          {completed ? 'FINISHED' : 'FINAL STAGE'}
        </span>
      </div>

      <div className={`logo-box ${successful ? 'success-logo' : ''}`}>
        {successful ? (
          <CheckCircle2 size={44} />
        ) : completed || failed ? (
          <AlertCircle size={44} />
        ) : (
          <Hourglass
            size={44}
            className="animated-hourglass"
          />
        )}
      </div>

      <h2 className="page-heading">
        {successful ? 'Download Complete' :
          completed ? 'Download Finished' :
          failed ? 'Download Failed' :
          'Downloading Videos'}
      </h2>

      <p className="subtitle">
        {successful
          ? 'Your video collection is ready on your computer.'
          : completed
          ? 'Processing finished. Review the results below.'
          : failed
          ? 'The download process encountered an error.'
          : 'Saving approved videos to your workspace...'}
      </p>

      <motion.div
        className="processing-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="progress-heading">
          <span>Download processing progress</span>
          <strong>{percent}%</strong>
        </div>

        <div className="analysis-progress-track">
          <motion.div
            className={`analysis-progress-fill ${successful ? 'green-fill' : ''}`}
            animate={{ width: `${percent}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>

        <div className="progress-caption">
          <span>{processed} / {total} processed</span>
          <span>{job?.quality}</span>
        </div>

        <div className="metric-grid">
          {[
            [Download, 'New Downloads', newDownloads, 'green'],
            [CheckCircle2, 'Already Downloaded', alreadyDownloaded, 'orange'],
            [ShieldCheck, 'Safety Blocked', blocked, 'neutral'],
            [XCircle, 'Failed', errors, 'red']
          ].map(([Icon, label, value, color]) => (
            <div
              key={label}
              className={`metric-card ${color}`}
            >
              <div className="metric-label">
                <Icon size={17} />
                {label}
              </div>
              <motion.strong
                key={value}
                initial={{ opacity: 0.6 }}
                animate={{ opacity: 1 }}
              >
                {value.toLocaleString('en-US')}
              </motion.strong>
            </div>
          ))}
        </div>

        <div className="elapsed-row">
          <Timer size={20} />
          <span>Download elapsed time</span>
          <strong>
            {formatTime(job?.elapsed_seconds)}
          </strong>
        </div>

        {completed && (
          <motion.div
            className="download-location"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <FolderOpen size={25} />
            <div>
              <strong>Download location</strong>
              <code>
                {`downloads/${activeCategory}/`}
              </code>
            </div>
          </motion.div>
        )}

        {(job?.error || streamError) && (
          <div className="connection-error">
            <AlertCircle size={17} />
            {job?.error || streamError}
          </div>
        )}

        {(completed || failed) && (
          <button
            className="primary-button"
            onClick={onNewSearch}
          >
            <RotateCcw size={19} />
            Start New Search
          </button>
        )}

        <div className="security-note">
          <ShieldCheck size={15} />
          Final download safety checks enabled
        </div>
      </motion.div>
    </div>
  )
}
