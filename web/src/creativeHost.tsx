import { FileImage } from 'lucide-react'
import { download } from './common'
import { Drawing, png } from './creative/Drawing'
import type { Action, Draft, T, View } from './creative/types'
export const Stage = Drawing
export const app = 'IAEA'
export const destination = 'AircraftPlot'
export const start = 'box'
export const extra = ({
  draft,
  t,
}: {
  draft: Draft
  view: View
  t: T
  setView: (s: Partial<View>) => void
}) => (
  <small>
    {t('投影図の編集を3Dモデルに引き継げます。', 'Open the edited geometry in the 3D studio.')}{' '}
    {draft.name}
  </small>
)
export function meshActions(draft: Draft, _view: View, t: T, _fail: () => void): Action[] {
  return [
    {
      label: t('立体図を保存 (.png)', 'Isometric view (.png)'),
      icon: <FileImage />,
      run: () =>
        png(draft).toBlob((blob) => {
          if (blob) download(blob, draft.id + '.png')
        }),
    },
  ]
}
